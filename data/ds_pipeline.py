# core/pipeline.py
import time
from typing import List
from models import ArxivPaper
from services.arxiv_fetcher import ArxivFetcher
from services.google_handler import GoogleAIHandler
from services.neo4j_handler import Neo4jHandler
from services.milvus_handler import MilvusHandler

class DataIngestionPipeline:
    def __init__(self):
        # Khởi tạo tất cả services tại đây (Dependency Injection container đơn giản)
        print("⚙️  Đang khởi động hệ thống xử lý...")
        self.arxiv = ArxivFetcher()
        self.google = GoogleAIHandler()
        self.neo4j = Neo4jHandler()
        # Milvus cần Google Handler để tạo embedding
        self.milvus = MilvusHandler(google_handler=self.google)

    def close(self):
        """Dọn dẹp tài nguyên khi tắt app"""
        self.neo4j.close()
        print("zzz Hệ thống đã tắt.")

    def run(self, topic: str, max_papers: int = 5, date: str = None):
        """
        Luồng xử lý chính: Fetch -> Check -> Enrich -> Store Graph -> Store Vector
        """
        start_time = time.time()
        if date:
            print(f"\n🚀 BẮT ĐẦU QUY TRÌNH XỬ LÝ CHỦ ĐỀ: '{topic}' (Ngày: {date})")
        else:
            print(f"\n🚀 BẮT ĐẦU QUY TRÌNH XỬ LÝ CHỦ ĐỀ: '{topic}'")

        # 1. Fetch Data
        papers = self.arxiv.fetch_latest_papers(topic, date=date)
        if not papers:
            print("📭 Không tìm thấy bài báo nào.")
            return

        new_count = 0
        
        for paper in papers:
            print(f"\n📄 Đang xử lý: [{paper.paper_id}] {paper.title[:50]}...")

            # 2. Check Existence (Tối ưu chi phí & hiệu năng)
            if self.neo4j.check_paper_exists(paper.paper_id):
                print(f"   ⏭️  Bài này đã tồn tại trong DB. Bỏ qua.")
                continue

            try:
                self._process_single_paper(paper)
                new_count += 1
            except Exception as e:
                print(f"   ❌ Lỗi khi xử lý bài {paper.paper_id}: {e}")
                # Continue loop, không crash app chỉ vì 1 bài lỗi

        duration = time.time() - start_time
        print(f"\n✅ HOÀN TẤT! Đã thêm mới {new_count}/{len(papers)} bài trong {duration:.2f}s.")

    def _process_single_paper(self, paper: ArxivPaper):
        """Hàm private xử lý logic sâu cho từng bài"""
        
        # 3. Enrich Data (Google Gemini Extract)
        # Bước này tốn tiền/quota, nên đặt sau bước check exists
        print("   🧠 Đang phân tích ngữ nghĩa (Google Gemini)...")
        knowledge = self.google.extract_knowledge(paper.title, paper.summary)
        
        # 4. Save to Graph (Neo4j)
        # Lưu cấu trúc quan hệ
        self.neo4j.save_enriched_paper(paper, knowledge)
        
        # 5. Save to Vector (Milvus)
        # Lưu embedding để search text
        self.milvus.add_paper(paper)
        
        print("   ✅ Đã lưu vào cả Graph & Vector DB.")