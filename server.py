from fastapi import FastAPI, Request, HTTPException, Query
from fastapi.responses import PlainTextResponse
import uvicorn
import os
import asyncio
import json
from configs.base_config import Config
from agents.arxiv_agent import Root_Agent
from services.messenger_service import MessengerService
from utils.runner_utils import create_runner, create_session, call_agent_async

app = FastAPI()
messenger = MessengerService()

# Global variables for agent runner
runner = None
session_id = None

async def init_agent():
    global runner, session_id
    if runner is None:
        runner = await create_runner(agent=Root_Agent)
        session_id = await create_session(runner, user_id="messenger_user")
        print("🤖 Agent initialized for Messenger.")

@app.get("/webhook", response_class=PlainTextResponse)
async def verify(
    mode: str = Query(None, alias="hub.mode"),
    token: str = Query(None, alias="hub.verify_token"),
    challenge: str = Query(None, alias="hub.challenge")
):
    """Xác minh Webhook với Facebook"""
    print("mode", mode)
    print("token", token)
    print("challenge", challenge)
    if mode and token:
        if mode == 'subscribe' and token == Config.VERIFY_TOKEN:
            print("✅ WEBHOOK_VERIFIED")
            return challenge
        else:
            print("❌ WEBHOOK_VERIFICATION_FAILED")
            raise HTTPException(status_code=403, detail="Forbidden")
    return "Hello World"

@app.post("/webhook")
async def webhook(request: Request):
    """Nhận tin nhắn từ Facebook"""
    data = await request.json()
    print("data", data)
    
    if data.get('object') == 'page':
        for entry in data.get('entry', []):
            for messaging_event in entry.get('messaging', []):
                if messaging_event.get('message'):
                    # Bỏ qua echo messages (tin nhắn bot tự gửi)
                    if messaging_event['message'].get('is_echo'):
                        continue
                        
                    sender_id = messaging_event['sender']['id']
                    message_text = messaging_event['message'].get('text')
                    
                    if message_text:
                        print(f"📩 Received: {message_text} from {sender_id}")
                        # Xử lý bất đồng bộ (fire and forget)
                        asyncio.create_task(handle_message(sender_id, message_text))
                        
        return PlainTextResponse("EVENT_RECEIVED", status_code=200)
    else:
        raise HTTPException(status_code=404, detail="Not Found")

async def handle_message(sender_id, text):
    global runner, session_id
    await init_agent()
        
    try:
        # 1. Gửi typing indicator (Optional)
        
        # 2. Gọi Agent
        response_text = await call_agent_async(
            runner=runner,
            user_id="messenger_user",
            session_id=session_id,
            query=text
        )
        
        # 3. Parse JSON response (nếu có)
        try:
            # Tìm JSON trong response_text (phòng trường hợp có text thừa)
            # Đơn giản nhất là thử parse toàn bộ
            response_json = json.loads(response_text)
            
            # Nếu là dict thì xử lý
            if isinstance(response_json, dict):
                answer = response_json.get("answer", "Không có câu trả lời.")
                sources = response_json.get("sources", [])
                
                if sources:
                    messenger.send_structured_message(sender_id, answer, sources)
                else:
                    messenger.send_message(sender_id, answer)
            else:
                 messenger.send_message(sender_id, str(response_text))

        except json.JSONDecodeError:
            # Fallback nếu agent không trả về JSON đúng
            messenger.send_message(sender_id, response_text)
            
    except Exception as e:
        print(f"❌ Error handling message: {e}")
        messenger.send_message(sender_id, "Xin lỗi, hệ thống đang gặp sự cố.")

if __name__ == '__main__':
    uvicorn.run(app, host='0.0.0.0', port=5000)
