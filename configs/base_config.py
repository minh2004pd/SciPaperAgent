import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # --- Google AI ---
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
    
    # Model config
    # text-embedding-004 là model mới nhất, 768 chiều
    GOOGLE_EMBEDDING_MODEL = "models/text-embedding-004" 
    GOOGLE_CHAT_MODEL = "gemini-2.5-flash" # Gemini 2.5 Flash (experimental)

    # --- Database ---
    NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
    NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password123")
    
    MILVUS_HOST = os.getenv("MILVUS_HOST", "localhost")
    MILVUS_PORT = os.getenv("MILVUS_PORT", "19530")
    MILVUS_COLLECTION = "arxiv_papers_google_v2"
    
    # LƯU Ý QUAN TRỌNG: Google Embedding dimension là 768
    EMBEDDING_DIM = 768

    # Facebook Messenger
    PAGE_ACCESS_TOKEN = os.getenv("PAGE_ACCESS_TOKEN", "default_token")
    VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "default_verify_token")
    PAGE_ID = os.getenv("PAGE_ID", "925911917275477")  # ID của Fanpage bạn