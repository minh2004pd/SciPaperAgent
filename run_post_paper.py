import asyncio
import os
from dotenv import load_dotenv
from utils.runner_utils import create_runner, create_session, call_agent_async
from agents.arxiv_agent import Root_Agent
from services.arxiv_fetcher import ArxivFetcher

# Load env vars
load_dotenv()

# ==========================================
# CẤU HÌNH BÀI BÁO CẦN ĐĂNG TẠI ĐÂY
# ==========================================
PAPER_URL = "https://arxiv.org/pdf/2511.21438" 
# ==========================================

async def main():
    print(f"🚀 Bắt đầu quy trình đăng bài cho: {PAPER_URL}")
    
    # 1. Lấy ID từ URL
    try:
        paper_id = PAPER_URL.split("/")[-1]
        # Xử lý trường hợp có version (v1, v2...)
        if 'v' in paper_id:
            paper_id = paper_id.split('v')[0]
    except:
        print("❌ URL không hợp lệ.")
        return

    # 2. Lấy thông tin bài báo
    print(f"📥 Đang lấy thông tin bài báo ID: {paper_id}...")
    fetcher = ArxivFetcher()
    paper = fetcher.fetch_paper_by_id(paper_id)
    
    if not paper:
        print("❌ Không tìm thấy bài báo.")
        return

    print(f"✅ Đã tìm thấy: {paper.title}")

    # 3. Khởi tạo Agent
    print("🤖 Đang khởi tạo Social Agent để viết caption...")
    runner = await create_runner(agent=Root_Agent)
    session_id = await create_session(runner, user_id="admin_poster")
    
    # 4. Tạo prompt cho Agent
    prompt = f"""
    Hãy đăng bài báo này lên Facebook giúp tôi.
    
    Thông tin bài báo:
    - Tiêu đề: {paper.title}
    - Tác giả: {', '.join(paper.authors[:3])} et al.
    - Tóm tắt: {paper.summary}
    - Link PDF: {paper.pdf_url}
    
    Yêu cầu:
    - Viết một caption thật hấp dẫn, sử dụng emoji.
    - Dùng tool `post_paper_to_facebook` để đăng (ưu tiên dùng ảnh nếu có link PDF).
    """
    
    # 5. Gọi Agent
    # call_agent_async(runner, user_id, session_id, query)
    await call_agent_async(
        runner=runner, 
        user_id="admin_poster", 
        session_id=session_id, 
        query=prompt
    )
    print("✨ Hoàn tất quy trình.")

if __name__ == "__main__":
    asyncio.run(main())
