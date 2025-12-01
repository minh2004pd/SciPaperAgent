import requests
from configs.base_config import Config

class MessengerService:
    def __init__(self):
        self.page_access_token = Config.PAGE_ACCESS_TOKEN
        self.api_url = f"https://graph.facebook.com/v19.0/me/messages?access_token={self.page_access_token}"

    def send_message(self, recipient_id, message_text):
        """Gửi tin nhắn văn bản đơn giản"""
        payload = {
            "recipient": {"id": recipient_id},
            "message": {"text": message_text}
        }
        return self._send_api_request(payload)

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
        except Exception as e:
            print(f"❌ [Messenger Error] {e}")
            if response:
                print(f"Response: {response.text}")
            return None
