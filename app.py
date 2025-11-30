import os
import asyncio
from agents.weather_agent import weather_agent
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm # For multi-model support
from google.adk.sessions import InMemorySessionService
from google.adk.runners import Runner
from google.genai import types # For creating message Content/Parts
from utils.agent_call_utils import call_agent_async
from dotenv import load_dotenv
load_dotenv()  # Load environment variables from .env file

import warnings
# Ignore all warnings
warnings.filterwarnings("ignore")

import logging
logging.basicConfig(level=logging.ERROR)

session_service = InMemorySessionService()

APP_NAME = "weather_app"
USER_ID = "user_1"
SESSION_ID = "session_001"

runner = Runner(
    agent=weather_agent,
    app_name=APP_NAME,
    session_service=session_service,
)   

print(f"Runner created for agent '{runner.agent.name}'.")

async def main():
    # Ensure session exists before running the agent
    await session_service.create_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=SESSION_ID,
    )

    query = "What's the weather like in Tokyo today?"
    await call_agent_async(
        query=query,
        runner=runner,
        user_id=USER_ID,
        session_id=SESSION_ID,
    )

if __name__ == '__main__':
    asyncio.run(main())