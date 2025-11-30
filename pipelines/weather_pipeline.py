import os
import asyncio
from agents.weather_agent import weather_agent
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm # For multi-model support
from google.adk.sessions import InMemorySessionService
from google.adk.runners import Runner
from google.genai import types # For creating message Content/Parts

import warnings
# Ignore all warnings
warnings.filterwarnings("ignore")

import logging
logging.basicConfig(level=logging.ERROR)

session_service = InMemorySessionService()

APP_NAME = "weather_app"
USER_ID = "user_1"
SESSION_ID = "session_001"

# async def main():
#     session = await session_service.create_session(
#         app_name=APP_NAME,
#         user_id=USER_ID,
#         session_id=SESSION_ID,
#     )
#     print(f"Session created: App='{APP_NAME}', User='{USER_ID}', Session='{SESSION_ID}'")


# if __name__ == '__main__':
#     asyncio.run(main())

runner = Runner(
    agent=weather_agent,
    app_name=APP_NAME,
    session_service=session_service,
)

print(f"Runner created for agent '{runner.agent.name}'.")