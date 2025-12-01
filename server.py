from flask import Flask, request, jsonify
import os
import asyncio
from configs.base_config import Config
from services.messenger_service import MessengerService
from utils.runner_utils import create_runner, create_session, call_agent_async
import json

app = Flask(__name__)
messenger = MessengerService()

# Global variables for agent runner
runner = None
session_id = None

async def init_agent():
    global runner, session_id
    runner = await create_runner()
    session_id = await create_session(runner, user_id="messenger_user")
    print("🤖 Agent initialized for Messenger.")

@app.route('/webhook', methods=['GET'])
def verify():
    """Xác minh Webhook với Facebook"""
    mode = request.args.get('hub.mode')
    token = request.args.get('hub.verify_token')
    challenge = request.args.get('hub.challenge')

    if mode and token:
        if mode == 'subscribe' and token == Config.VERIFY_TOKEN:
            print("✅ WEBHOOK_VERIFIED")
            return challenge, 200
        else:
            return 'Forbidden', 403
    return 'Hello World', 200

@app.route('/webhook', methods=['POST'])
def webhook():
    """Nhận tin nhắn từ Facebook"""
    data = request.json
    
    if data['object'] == 'page':
        for entry in data['entry']:
            for messaging_event in entry['messaging']:
                if messaging_event.get('message'):
                    sender_id = messaging_event['sender']['id']
                    message_text = messaging_event['message'].get('text')
                    
                    if message_text:
                        print(f"📩 Received: {message_text} from {sender_id}")
                        # Xử lý bất đồng bộ
                        asyncio.run(handle_message(sender_id, message_text))
                        
        return 'EVENT_RECEIVED', 200
    else:
        return 'Not Found', 404

async def handle_message(sender_id, text):
    global runner, session_id
    if not runner:
        await init_agent()
        
    try:
        # 1. Gửi typing indicator (Optional - chưa implement)
        
        # 2. Gọi Agent
        response_text = await call_agent_async(
            runner=runner,
            user_id="messenger_user",
            session_id=session_id,
            query=text
        )
        
        # 3. Parse JSON response (nếu có)
        try:
            response_json = json.loads(response_text)
            answer = response_json.get("answer", "Không có câu trả lời.")
            sources = response_json.get("sources", [])
            
            # 4. Gửi phản hồi
            if sources:
                messenger.send_structured_message(sender_id, answer, sources)
            else:
                messenger.send_message(sender_id, answer)
                
        except json.JSONDecodeError:
            # Fallback nếu agent không trả về JSON đúng
            messenger.send_message(sender_id, response_text)
            
    except Exception as e:
        print(f"❌ Error handling message: {e}")
        messenger.send_message(sender_id, "Xin lỗi, hệ thống đang gặp sự cố.")

if __name__ == '__main__':
    # Initialize agent loop if needed, but Flask runs in main thread
    # For simplicity, we init agent lazily in handle_message or here
    app.run(host='0.0.0.0', port=5000)
