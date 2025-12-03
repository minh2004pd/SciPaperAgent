import requests
import tempfile
import os
from pdf2image import convert_from_path

def download_pdf_and_convert_to_image(pdf_url: str) -> str:
    """
    Tải PDF từ URL và chuyển đổi trang đầu tiên thành ảnh.
    Trả về đường dẫn file ảnh tạm thời.
    """
    try:
        # 1. Tải PDF
        print(f"📥 Downloading PDF from {pdf_url}...")
        response = requests.get(pdf_url, stream=True)
        response.raise_for_status()

        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_pdf:
            for chunk in response.iter_content(chunk_size=8192):
                temp_pdf.write(chunk)
            temp_pdf_path = temp_pdf.name

        # 2. Convert to Image (Page 1)
        print(f"🖼️ Converting PDF to Image...")
        images = convert_from_path(temp_pdf_path, first_page=1, last_page=1)
        
        if not images:
            return None

        # 3. Save Image
        with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as temp_img:
            images[0].save(temp_img.name, 'JPEG')
            temp_img_path = temp_img.name
            
        # Cleanup PDF
        os.remove(temp_pdf_path)
        
        print(f"✅ Image saved at {temp_img_path}")
        return temp_img_path

    except Exception as e:
        print(f"❌ Error converting PDF to Image: {e}")
        return None
