from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class ArxivPaper(BaseModel):
    """Data Model chuẩn hóa cho một bài báo"""
    paper_id: str
    title: str
    summary: str
    authors: List[str]
    categories: List[str]
    pdf_url: str
    published_at: datetime
    
    # Tạo text đại diện để nhúng (embed) vào VectorDB
    def to_embedding_text(self) -> str:
        return f"Title: {self.title}. Abstract: {self.summary}"