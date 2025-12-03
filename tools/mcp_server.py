from fastmcp import FastMCP
from tools.arxiv_tool import search_papers
from tools.facebook_tool import post_paper_to_facebook

# Initialize MCP server
mcp = FastMCP("ArxivPaperBot 🚀")

# Register search_papers tool
@mcp.tool()
def search_arxiv_papers(query: str, top_k: int = 5) -> str:
    """
    Tìm kiếm papers từ Arxiv API.
    
    Args:
        query: Từ khóa tìm kiếm
        top_k: Số lượng papers tối đa (mặc định: 5)
    
    Returns:
        JSON string chứa danh sách papers
    """
    import json
    results = search_papers(query, top_k)
    return json.dumps(results, ensure_ascii=False, indent=2)

# Register post_paper_to_facebook tool
@mcp.tool()
def post_to_facebook(message: str, link: str = None) -> str:
    """
    Đăng bài lên Facebook Page.
    
    Args:
        message: Nội dung bài viết (caption)
        link: Link bài báo (PDF URL)
    
    Returns:
        Kết quả đăng bài
    """
    result = post_paper_to_facebook(message, link)
    return result

if __name__ == "__main__":
    # Run MCP server
    mcp.run()

