from neo4j import GraphDatabase
from configs.base_config import Config
from models.arxiv_model import ArxivPaper
from typing import Dict, Any

class Neo4jHandler:
    def __init__(self):
        try:
            self.driver = GraphDatabase.driver(
                Config.NEO4J_URI, 
                auth=(Config.NEO4J_USER, Config.NEO4J_PASSWORD)
            )
            self.verify_connectivity()
            self.create_indexes() # Tạo index để tăng tốc độ
        except Exception as e:
            print(f"❌ [Neo4j] Không thể kết nối: {e}")

    def close(self):
        if self.driver:
            self.driver.close()

    def verify_connectivity(self):
        import time
        max_retries = 5
        retry_delay = 5
        
        for attempt in range(max_retries):
            try:
                self.driver.verify_connectivity()
                print("🔌 [Neo4j] Kết nối thành công.")
                return
            except Exception as e:
                if attempt < max_retries - 1:
                    print(f"⚠️ [Neo4j] Kết nối thất bại (lần {attempt + 1}/{max_retries}): {e}")
                    print(f"⏳ Đang thử lại sau {retry_delay}s...")
                    time.sleep(retry_delay)
                else:
                    print(f"❌ [Neo4j] Không thể kết nối sau {max_retries} lần thử.")
                    raise e
    
    def check_paper_exists(self, paper_id: str) -> bool:
        """Kiểm tra nhanh xem bài báo đã có trong DB chưa để tránh xử lý lặp"""
        query = "MATCH (p:Paper {id: $id}) RETURN count(p) > 0 as exists"
        with self.driver.session() as session:
            result = session.run(query, id=paper_id)
            return result.single()["exists"]

    def create_indexes(self):
        """Tạo ràng buộc và index để tối ưu hiệu năng"""
        queries = [
            "CREATE CONSTRAINT paper_id_unique IF NOT EXISTS FOR (p:Paper) REQUIRE p.id IS UNIQUE",
            "CREATE INDEX author_name_index IF NOT EXISTS FOR (a:Author) ON (a.name)",
            "CREATE INDEX concept_name_index IF NOT EXISTS FOR (c:Concept) ON (c.name)"
        ]
        with self.driver.session() as session:
            for q in queries:
                session.run(q)

    def save_enriched_paper(self, paper: ArxivPaper, extraction_data: Dict[str, Any] = None):
        """
        Lưu Paper cùng với thông tin trích xuất từ AI (Entities/Concepts).
        
        Args:
            paper: Object ArxivPaper
            extraction_data: Dict trả về từ Google Gemini (main_topics, technologies, etc.)
        """
        
        # Nếu AI không trích xuất được gì thì dùng dict rỗng để tránh lỗi
        if not extraction_data:
            extraction_data = {
                "main_topics": [],
                "technologies": [],
                "problems_solved": []
            }

        query = """
        MERGE (p:Paper {id: $id})
        SET p.title = $title, 
            p.url = $url, 
            p.published = $published,
            p.summary = $summary

        // 1. Quan hệ Tác giả (Authors)
        FOREACH (auth_name IN $authors |
            MERGE (a:Author {name: auth_name})
            MERGE (p)-[:WROTE_BY]->(a)
        )
        
        // 2. Quan hệ Danh mục (Categories - data gốc từ Arxiv)
        FOREACH (cat_name IN $categories |
            MERGE (c:Category {name: cat_name})
            MERGE (p)-[:IN_CATEGORY]->(c)
        )
        
        // --- PHẦN ENRICHED DATA TỪ GOOGLE GEMINI ---

        // 3. Công nghệ/Thuật toán (Technologies)
        FOREACH (tech_name IN $technologies |
            MERGE (t:Concept {name: tech_name})
            SET t.type = 'Technology'
            MERGE (p)-[:USES_METHOD]->(t)
        )

        // 4. Chủ đề chính (Main Topics)
        FOREACH (topic_name IN $topics |
            MERGE (t:Concept {name: topic_name})
            // Chỉ set type nếu chưa có (ưu tiên Technology nếu trùng tên)
            ON CREATE SET t.type = 'Topic' 
            MERGE (p)-[:DISCUSSES]->(t)
        )
        
        // 5. Vấn đề giải quyết (Problems Solved)
        FOREACH (prob_name IN $problems |
            MERGE (pb:Problem {name: prob_name})
            MERGE (p)-[:SOLVES]->(pb)
        )
        """
        
        try:
            with self.driver.session() as session:
                session.run(query, 
                            id=paper.paper_id,
                            title=paper.title,
                            url=paper.pdf_url,
                            published=paper.published_at.isoformat(),
                            summary=paper.summary,
                            authors=paper.authors,
                            categories=paper.categories,
                            # Data từ AI
                            technologies=extraction_data.get('technologies', []),
                            topics=extraction_data.get('main_topics', []),
                            problems=extraction_data.get('problems_solved', [])
                )
            print(f"🕸️ [Neo4j] Đã lưu Knowledge Graph: {paper.title[:30]}...")
        except Exception as e:
            print(f"❌ [Neo4j Error] Lỗi khi lưu node: {e}")

    def get_graph_context(self, paper_ids: list[str]) -> Dict[str, Any]:
        """
        Lấy thông tin ngữ cảnh từ Knowledge Graph cho danh sách bài báo.
        Trả về: Các concept liên quan, tác giả chung, và các bài báo liên quan khác.
        """
        if not paper_ids:
            return {}

        query = """
        MATCH (p:Paper)
        WHERE p.id IN $paper_ids
        
        // 1. Tìm các Concept chung (Topics/Technologies)
        OPTIONAL MATCH (p)-[:DISCUSSES|USES_METHOD]->(c:Concept)
        WITH p, collect(distinct c.name) as concepts
        
        // 2. Tìm các Tác giả
        OPTIONAL MATCH (p)-[:WROTE_BY]->(a:Author)
        WITH p, concepts, collect(distinct a.name) as authors
        
        // 3. Tìm các bài báo liên quan (cùng Concept hoặc cùng Tác giả)
        // Giới hạn số lượng để không quá tải
        OPTIONAL MATCH (p)-[:DISCUSSES|USES_METHOD]->(c:Concept)<-[:DISCUSSES|USES_METHOD]-(related:Paper)
        WHERE NOT related.id IN $paper_ids
        WITH p, concepts, authors, collect(distinct related.title)[..3] as related_papers
        
        RETURN p.id as paper_id, p.summary as summary, concepts, authors, related_papers
        """
        
        context = {}
        try:
            with self.driver.session() as session:
                result = session.run(query, paper_ids=paper_ids)
                for record in result:
                    context[record["paper_id"]] = {
                        "summary": record["summary"],
                        "concepts": record["concepts"],
                        "authors": record["authors"],
                        "related_papers_titles": record["related_papers"]
                    }
            return context
        except Exception as e:
            print(f"❌ [Neo4j Error] Lỗi khi lấy context: {e}")
            return {}