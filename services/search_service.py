from typing import List, Dict, Any
from services.milvus_handler import MilvusHandler
from services.neo4j_handler import Neo4jHandler
from services.google_handler import GoogleAIHandler
from services.arxiv_fetcher import ArxivFetcher
from models.arxiv_model import ArxivPaper

class SearchService:
    def __init__(self):
        # Initialize handlers
        # Note: In a real app, these should be singletons or injected
        self.google = GoogleAIHandler()
        self.milvus = MilvusHandler(google_handler=self.google)
        self.neo4j = Neo4jHandler()
        self.arxiv = ArxivFetcher()

    def search(self, query: str, top_k: int = 5, alpha: float = 0.6) -> List[Dict[str, Any]]:
        """
        Thực hiện tìm kiếm toàn diện:
        1. Hybrid Search (Milvus) để lấy danh sách bài báo phù hợp nhất.
        2. Graph Context (Neo4j) để lấy thông tin bổ sung (concepts, related papers).
        """
        print(f"🔍 Searching for: '{query}' (alpha={alpha})...")
        
        # 1. Hybrid Search
        search_results = self.milvus.search_similar(query, top_k=top_k, alpha=alpha)
        
        if not search_results:
            print(f"⚠️ Không tìm thấy kết quả trong DB cho '{query}'. Đang tìm kiếm trên Arxiv...")
            # Fallback: Fetch from Arxiv
            new_papers = self.arxiv.fetch_latest_papers(query)
            
            if not new_papers:
                return []
            
            # Process and store new papers
            formatted_results = []
            for paper in new_papers:
                # Check existence
                if self.neo4j.check_paper_exists(paper.paper_id):
                    continue
                    
                try:
                    # Enrich
                    print(f"   🧠 Đang phân tích ngữ nghĩa cho bài mới: {paper.title[:30]}...")
                    knowledge = self.google.extract_knowledge(paper.title, paper.summary)
                    
                    # Store to Neo4j
                    self.neo4j.save_enriched_paper(paper, knowledge)
                    
                    # Store to Milvus
                    self.milvus.add_paper(paper)
                    
                    # Format for return
                    formatted_results.append({
                        "paper_id": paper.paper_id,
                        "title": paper.title,
                        "url": paper.pdf_url,
                        "score": 1.0, # New paper, high relevance assumed for fallback
                        "graph_context": {
                            "summary": paper.summary,
                            "concepts": knowledge.get('main_topics', []) + knowledge.get('technologies', []),
                            "authors": paper.authors,
                            "related_papers_titles": []
                        }
                    })
                except Exception as e:
                    print(f"❌ Lỗi khi xử lý bài mới {paper.paper_id}: {e}")
            
            return formatted_results

        # Extract paper IDs from Milvus results
        # Milvus returns a list of hits. Each hit has .entity.get() or similar depending on version.
        # Assuming pymilvus ORM style: result is a list of hits.
        # Let's inspect the result structure from MilvusHandler.
        # It returns `results` from `collection.hybrid_search`.
        # Usually it's a list (for each query) of hits. Since we query 1 text, it's results[0].
        
        hits = search_results[0] # Single query
        
        paper_ids = []
        formatted_results = []
        
        for hit in hits:
            # hit.entity.get("field_name")
            p_id = hit.entity.get("paper_id")
            paper_ids.append(p_id)
            
            formatted_results.append({
                "paper_id": p_id,
                "title": hit.entity.get("title"),
                "url": hit.entity.get("url"),
                "score": hit.score, # Weighted score
                "graph_context": {} # Placeholder
            })
            
        # 2. Get Graph Context
        print(f"🕸️ Fetching graph context for {len(paper_ids)} papers...")
        graph_context = self.neo4j.get_graph_context(paper_ids)
        
        # 3. Merge Context
        for res in formatted_results:
            p_id = res["paper_id"]
            if p_id in graph_context:
                res["graph_context"] = graph_context[p_id]
                
        return formatted_results

    def close(self):
        self.neo4j.close()
