import google.generativeai as genai
from google.generativeai.types import FunctionDeclaration, Tool
from configs.base_config import Config
from services.milvus_handler import MilvusHandler
from services.neo4j_handler import Neo4jHandler
from services.google_handler import GoogleAIHandler
import json

class PaperQAAgent:
    def __init__(self):
        # Initialize Services
        self.google_handler = GoogleAIHandler()
        self.milvus = MilvusHandler(self.google_handler)
        self.neo4j = Neo4jHandler()
        
        # Define Tools
        self.tools = [
            self._get_search_tool(),
            self._get_detail_tool(),
            self._get_related_tool()
        ]
        
        # Configure Model with Tools
        self.model = genai.GenerativeModel(
            model_name=Config.GOOGLE_CHAT_MODEL,
            tools=self.tools,
            system_instruction="""
            You are an AI Research Assistant specialized in Computer Science papers.
            
            Your goal is to help users find papers, understand concepts, and explore relationships between research.
            
            **Guidelines:**
            1. ALWAYS search for papers first if the user asks about a topic.
            2. Use `get_paper_details` to get full summary and metadata when a specific paper is mentioned.
            3. Use `find_related_papers` to explore connections.
            4. Cite paper titles and IDs in your answers.
            5. Be concise but informative.
            """
        )
        
        self.chat_session = self.model.start_chat(enable_automatic_function_calling=True)

    def _get_search_tool(self):
        return lambda query: self._search_papers(query)
    
    def _get_detail_tool(self):
        return lambda paper_id: self._get_paper_details(paper_id)

    def _get_related_tool(self):
        return lambda paper_id: self._find_related_papers(paper_id)

    # --- Tool Implementations ---

    def _search_papers(self, query: str):
        """Search for research papers based on a topic or keyword."""
        print(f"🔎 [Agent] Searching for: '{query}'")
        results = self.milvus.search_similar(query, top_k=5)
        # Milvus returns objects, need to serialize to list of dicts
        clean_results = []
        for hit in results:
            for item in hit:
                clean_results.append({
                    "id": item.id,
                    "title": item.entity.get("title"),
                    "url": item.entity.get("url"),
                    "score": item.score
                })
        return clean_results

    def _get_paper_details(self, paper_id: str):
        """Get detailed information (summary, authors, concepts) about a specific paper by ID."""
        print(f"📖 [Agent] Getting details for: {paper_id}")
        query = """
        MATCH (p:Paper {id: $id})
        OPTIONAL MATCH (p)-[:WROTE_BY]->(a:Author)
        OPTIONAL MATCH (p)-[:USES_METHOD]->(t:Concept)
        OPTIONAL MATCH (p)-[:SOLVES]->(pr:Problem)
        RETURN p.title as title, p.summary as summary, p.published as published,
               collect(DISTINCT a.name) as authors,
               collect(DISTINCT t.name) as technologies,
               collect(DISTINCT pr.name) as problems
        """
        with self.neo4j.driver.session() as session:
            result = session.run(query, id=paper_id).single()
            if result:
                return dict(result)
            return {"error": "Paper not found"}

    def _find_related_papers(self, paper_id: str):
        """Find papers related to the given paper ID based on shared authors or concepts."""
        print(f"🔗 [Agent] Finding related papers for: {paper_id}")
        query = """
        MATCH (p:Paper {id: $id})-[:USES_METHOD|DISCUSSES]->(c:Concept)<-[:USES_METHOD|DISCUSSES]-(other:Paper)
        RETURN other.id as id, other.title as title, count(c) as common_concepts
        ORDER BY common_concepts DESC
        LIMIT 5
        """
        with self.neo4j.driver.session() as session:
            results = session.run(query, id=paper_id)
            return [dict(r) for r in results]

    # --- Chat Interface ---

    def chat(self, user_input: str):
        try:
            response = self.chat_session.send_message(user_input)
            return response.text
        except Exception as e:
            return f"❌ Error: {e}"
