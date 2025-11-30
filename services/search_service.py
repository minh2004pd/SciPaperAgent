from typing import List, Dict, Any
from services.milvus_handler import MilvusHandler
from services.neo4j_handler import Neo4jHandler
from services.google_handler import GoogleAIHandler

class SearchService:
    def __init__(self):
        # Initialize handlers
        # Note: In a real app, these should be singletons or injected
        self.google = GoogleAIHandler()
        self.milvus = MilvusHandler(google_handler=self.google)
        self.neo4j = Neo4jHandler()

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
            return []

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
