import requests
from configs.base_config import Config

class MessengerService:
    def __init__(self):
        self.page_access_token = Config.PAGE_ACCESS_TOKEN
        # Sử dụng Page ID thay vì 'me' để tránh lỗi permission
        # Bạn cần thêm PAGE_ID vào Config
        self.page_id = Config.PAGE_ID if hasattr(Config, 'PAGE_ID') else "me"
        self.api_url = f"https://graph.facebook.com/v19.0/{self.page_id}/messages?access_token={self.page_access_token}"

    def send_message(self, recipient_id, message_text):
        """Gửi tin nhắn văn bản đơn giản (tự động chia nhỏ nếu quá dài)"""
        # Facebook Messenger giới hạn 2000 ký tự mỗi tin
        MAX_LENGTH = 2000
        
        if len(message_text) <= MAX_LENGTH:
            payload = {
                "recipient": {"id": recipient_id},
                "message": {"text": message_text}
            }
            return self._send_api_request(payload)
        else:
            # Chia tin nhắn thành nhiều phần
            chunks = []
            while len(message_text) > 0:
                if len(message_text) <= MAX_LENGTH:
                    chunks.append(message_text)
                    break
                else:
                    # Tìm vị trí ngắt tốt nhất (ưu tiên xuống dòng hoặc dấu câu)
                    split_pos = message_text.rfind('\n', 0, MAX_LENGTH)
                    if split_pos == -1:
                        split_pos = message_text.rfind('. ', 0, MAX_LENGTH)
                    if split_pos == -1:
                        split_pos = MAX_LENGTH
                    
                    chunks.append(message_text[:split_pos])
                    message_text = message_text[split_pos:].lstrip()
            
            # Gửi từng phần
            for i, chunk in enumerate(chunks):
                payload = {
                    "recipient": {"id": recipient_id},
                    "message": {"text": f"[{i+1}/{len(chunks)}]\n{chunk}" if len(chunks) > 1 else chunk}
                }
                result = self._send_api_request(payload)
                if not result:
                    return None
            return True

    def send_structured_message(self, recipient_id, text, papers):
        """Gửi tin nhắn kèm danh sách bài báo (Generic Template)"""
        elements = []
        for paper in papers[:5]: # Giới hạn 5 bài để hiển thị đẹp
            elements.append({
                "title": paper.get('title', 'No Title')[:80], # Giới hạn ký tự của FB
                "subtitle": paper.get('published', '') + " - " + paper.get('id', ''),
                "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/25/Arxiv_logo_2022.svg/1200px-Arxiv_logo_2022.svg.png", # Placeholder image
                "default_action": {
                    "type": "web_url",
                    "url": paper.get('url', 'https://arxiv.org'),
                    "webview_height_ratio": "tall",
                },
                "buttons": [
                    {
                        "type": "web_url",
                        "url": paper.get('url', 'https://arxiv.org'),
                        "title": "Xem PDF"
                    }
                ]
            })

        payload = {
            "recipient": {"id": recipient_id},
            "message": {
                "attachment": {
                    "type": "template",
                    "payload": {
                        "template_type": "generic",
                        "elements": elements
                    }
                }
            }
        }
        
        # Gửi text trước (nếu có)
        if text:
            self.send_message(recipient_id, text)
            
        return self._send_api_request(payload)

    def _send_api_request(self, payload):
        try:
            response = requests.post(self.api_url, json=payload)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as e:
            print(f"❌ [Messenger Error] {e}")
            print(f"Response Status: {response.status_code}")
            print(f"Response Body: {response.text}")
            return None
        except Exception as e:
            print(f"❌ [Messenger Error] {e}")
            return None
    def post_to_feed(self, message, link=None):
        """Đăng bài lên Facebook Page Feed"""
        url = f"https://graph.facebook.com/v19.0/{self.page_id}/feed"
        payload = {
            "message": message,
            "access_token": self.page_access_token
        }
        if link:
            payload["link"] = link
            
        try:
            response = requests.post(url, json=payload)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as e:
            print(f"❌ [Facebook Post Error] {e}")
            print(f"Response Body: {response.text}")
            return None
        except Exception as e:
            print(f"❌ [Facebook Post Error] {e}")
            return None
    
    def post_photo(self, message, image_path, link=None):
        """Đăng ảnh lên Facebook Page Feed"""
        url = f"https://graph.facebook.com/v19.0/{self.page_id}/photos"
        
        # Thêm link vào caption nếu có
        if link:
            message = f"{message}\n\n🔗 Đọc thêm: {link}"
        
        try:
            with open(image_path, 'rb') as img_file:
                payload = {
                    "message": message,
                    "access_token": self.page_access_token
                }
                files = {
                    "source": img_file
                }
                
                response = requests.post(url, data=payload, files=files)
                response.raise_for_status()
                return response.json()
                
        except requests.exceptions.HTTPError as e:
            print(f"❌ [Facebook Photo Error] {e}")
            print(f"Response Body: {response.text}")
            return None
        except Exception as e:
            print(f"❌ [Facebook Photo Error] {e}")
            return None

