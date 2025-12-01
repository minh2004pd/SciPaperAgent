from typing import List, Dict, Any  
from services.search_service import SearchService  

def search_papers(query: str, top_k: int = 5, alpha: float = 0.6) -> List[Dict[str, Any]]:  
    """Tìm kiếm papers sử dụng hybrid search (Milvus + Neo4j) với fallback Arxiv.  
      
    Args:  
        query: Câu hỏi hoặc từ khóa tìm kiếm  
        top_k: Số lượng kết quả trả về (mặc định: 5)  
        alpha: Tỷ lệ hybrid search (mặc định: 0.6)  
      
    Returns:  
        Danh sách papers với thông tin chi tiết và graph context  
    """  
    search_service = SearchService()  
    try:  
        results = search_service.search(query, top_k=top_k, alpha=alpha)  
        return results  
    finally:  
        search_service.close() 