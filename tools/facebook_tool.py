from services.messenger_service import MessengerService
from utils.pdf_utils import download_pdf_and_convert_to_image
import os

def post_paper_to_facebook(message: str, link: str = None):
    """
    Đăng một bài viết lên Facebook Page.
    Nếu có link PDF, sẽ tự động tải và chuyển trang đầu thành ảnh để đăng.
    
    Args:
        message (str): Nội dung bài viết (status).
        link (str, optional): Link bài báo hoặc tài liệu đính kèm.
    """
    service = MessengerService()
    
    # Thử convert PDF sang ảnh nếu link là PDF
    image_path = None
    if link and (".pdf" in link or "/pdf/" in link):  # Hỗ trợ cả arxiv.org/pdf/xxx
        print(f"🖼️ Đang xử lý ảnh từ PDF: {link}")
        image_path = download_pdf_and_convert_to_image(link)
        
    result = None
    if image_path:
        # Đăng ảnh kèm link
        print("📸 Đăng bài kèm ảnh và link...")
        result = service.post_photo(message, image_path, link)
        # Cleanup ảnh tạm
        try:
            os.remove(image_path)
        except:
            pass
    else:
        # Đăng link thường
        print("🔗 Đăng bài kèm link...")
        result = service.post_to_feed(message, link)

    if result:
        return f"Đăng bài thành công! ID: {result.get('id')}"
    else:
        return "Đăng bài thất bại. Vui lòng kiểm tra log."
