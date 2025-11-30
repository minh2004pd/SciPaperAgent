import google.generativeai as genai
from configs.base_config import Config
import json
import typing_extensions as typing # Để định nghĩa schema JSON output

class GoogleAIHandler:
    def __init__(self):
        genai.configure(api_key=Config.GOOGLE_API_KEY)
        self.embedding_model = Config.GOOGLE_EMBEDDING_MODEL
        
        # Cấu hình model chat để trả về JSON (Structured Output)
        self.model = genai.GenerativeModel(
            Config.GOOGLE_CHAT_MODEL,
            generation_config={"response_mime_type": "application/json"}
        )
        
        # Model dùng để viết văn (trả về text thường)
        self.writer_model = genai.GenerativeModel(Config.GOOGLE_CHAT_MODEL)

    def get_embedding(self, text: str) -> list[float]:
        """Tạo vector embedding từ text"""
        # Google API hỗ trợ task_type để tối ưu vector
        result = genai.embed_content(
            model=self.embedding_model,
            content=text,
            task_type="retrieval_document",
            title="Arxiv Paper Abstract" 
        )
        return result['embedding']

    def extract_knowledge(self, title: str, summary: str):
        """Dùng Gemini Flash để trích xuất entity cho Neo4j"""
        prompt = f"""
        Extract key information from this research paper for a Knowledge Graph.
        
        Paper Title: {title}
        Abstract: {summary}
        
        Return a JSON object with this schema:
        {{
            "main_topics": ["List of broad topics e.g., NLP, Vision"],
            "technologies": ["List of specific methods/models e.g., Transformer, LSTM"],
            "problems_solved": ["List of problems addressed e.g., Hallucination, Latency"],
            "verdict": "A short 1-sentence assessment of the paper's novelty."
        }}
        """
        
        try:
            response = self.model.generate_content(prompt)
            return json.loads(response.text)
        except Exception as e:
            print(f"⚠️ Google AI Error: {e}")
            return None

    def draft_facebook_post(self, title: str, summary: str, related_titles: list[str]) -> str:
        """Viết bài đăng Facebook dựa trên bài báo và các bài liên quan"""
        related_text = "\n- ".join(related_titles)
        
        prompt = f"""
        Act as an AI Research Influencer on Facebook. Write a engaging post about this new Arxiv paper.
        
        **Paper**: {title}
        **Summary**: {summary}
        
        **Context (Similar papers)**:
        - {related_text}
        
        **Requirements**:
        1. Use emojis 🚀🤖.
        2. Keep it under 200 words.
        3. Explain the technical value simply.
        4. Add relevant hashtags.
        5. If there are similar papers, mention "Similar to..." briefly.
        """
        
        response = self.writer_model.generate_content(prompt)
        return response.text