from pymilvus import (
    connections, Collection, CollectionSchema, FieldSchema, DataType, utility,
    AnnSearchRequest, WeightedRanker # <-- Import thêm cho Hybrid Search
)
from configs.base_config import Config
from services.google_handler import GoogleAIHandler
from models.arxiv_model import ArxivPaper
import mmh3 # Thư viện băm chuỗi thành số
from collections import Counter
import re

from services.bm25_encoder import BM25Encoder

class MilvusHandler:
    def __init__(self, google_handler: GoogleAIHandler):
        self.google = google_handler
        self.bm25 = BM25Encoder() # Initialize BM25 Encoder
        
        print(f"🔌 Kết nối Milvus tại {Config.MILVUS_HOST}:{Config.MILVUS_PORT}...")
        connections.connect("default", host=Config.MILVUS_HOST, port=Config.MILVUS_PORT)
        
        self.collection_name = Config.MILVUS_COLLECTION
        self.collection = self._init_collection()

    def _init_collection(self):
        # Nếu collection đã tồn tại, sử dụng lại
        if utility.has_collection(self.collection_name):
            col = Collection(self.collection_name)
            # Đảm bảo index tồn tại trước khi load
            self._create_indexes(col)
            col.load()
            return col
            
        print("🆕 Tạo Collection mới với Hybrid Search Schema...")
        fields = [
            FieldSchema(name="paper_id", dtype=DataType.VARCHAR, max_length=128, is_primary=True),
            FieldSchema(name="title", dtype=DataType.VARCHAR, max_length=1024),
            FieldSchema(name="url", dtype=DataType.VARCHAR, max_length=512),
            
            # 1. Dense Vector (Google Embedding - Ngữ nghĩa)
            FieldSchema(name="dense_vector", dtype=DataType.FLOAT_VECTOR, dim=Config.EMBEDDING_DIM),
            
            # 2. Sparse Vector (BM25 Keyword - Từ khóa chính xác)
            FieldSchema(name="sparse_vector", dtype=DataType.SPARSE_FLOAT_VECTOR)
        ]
        
        schema = CollectionSchema(fields, "Arxiv Papers Hybrid Store")
        col = Collection(self.collection_name, schema)
        
        self._create_indexes(col)
        
        col.load()
        return col

    def _create_indexes(self, col: Collection):
        """Tạo index nếu chưa có"""
        print("🏗️ Đang kiểm tra/tạo index...")
        # Index cho Dense Vector
        try:
            col.create_index("dense_vector", {"index_type": "IVF_FLAT", "metric_type": "L2", "params": {"nlist": 128}})
        except Exception as e:
            print(f"⚠️ Dense index error (có thể đã tồn tại): {e}")

        # Index cho Sparse Vector
        try:
            col.create_index("sparse_vector", {"index_type": "SPARSE_INVERTED_INDEX", "metric_type": "IP"})
        except Exception as e:
            print(f"⚠️ Sparse index error (có thể đã tồn tại): {e}")

    def add_paper(self, paper: ArxivPaper):
        text_to_embed = paper.to_embedding_text()
        
        # 1. Update BM25 stats & Encode
        self.bm25.fit([text_to_embed]) # Update stats with new paper
        sparse_vec = self.bm25.encode_documents([text_to_embed])[0]
        
        # 2. Tạo Dense Vector (Google)
        dense_vec = self.google.get_embedding(text_to_embed)
        
        # Insert cả 2 loại vector
        data = [
            [paper.paper_id], 
            [paper.title], 
            [paper.pdf_url],
            [dense_vec], 
            [sparse_vec]
        ]
        self.collection.insert(data)
        print(f"✅ [Milvus] Saved Hybrid (Dense+BM25): {paper.title[:30]}...")

    def search_similar(self, query_text: str, top_k=3, alpha=0.6):
        """
        Thực hiện Hybrid Search: Kết hợp kết quả từ Dense và Sparse (BM25)
        
        Args:
            query_text: Câu truy vấn
            top_k: Số lượng kết quả trả về
            alpha: Trọng số cho Dense Vector (0.0 -> 1.0). 
                   1.0 = 100% Dense (Semantic), 0.0 = 100% Sparse (Keyword).
        """
        # 1. Chuẩn bị Vector cho Query
        query_dense = self.google.get_embedding(query_text)
        query_sparse = self.bm25.encode_queries([query_text])[0]
        
        # 2. Tạo Request tìm kiếm Dense (Semantic)
        search_param_dense = {
            "data": [query_dense],
            "anns_field": "dense_vector",
            "param": {"metric_type": "L2", "params": {"nprobe": 10}},
            "limit": top_k
        }
        req_dense = AnnSearchRequest(**search_param_dense)
        
        # 3. Tạo Request tìm kiếm Sparse (Keyword/BM25)
        search_param_sparse = {
            "data": [query_sparse],
            "anns_field": "sparse_vector",
            "param": {"metric_type": "IP", "params": {}}, # Sparse dùng Inner Product
            "limit": top_k
        }
        req_sparse = AnnSearchRequest(**search_param_sparse)
        
        # 4. Thực hiện Hybrid Search với Reranker
        # WeightedRanker: Kết hợp điểm số. 
        # Score = alpha * DenseScore + (1-alpha) * SparseScore
        ranker = WeightedRanker(alpha, 1.0 - alpha) 
        
        results = self.collection.hybrid_search(
            reqs=[req_dense, req_sparse], # Gửi cả 2 request
            rerank=ranker,
            limit=top_k,
            output_fields=["title", "url", "paper_id"] # Lấy thêm paper_id để query Graph
        )
        
        return results