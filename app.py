import os
import asyncio
from agents.weather_agent import weather_agent
from google.adk.agents import Agent
# from google.adk.models.lite_llm import LiteLlm # For multi-model support
from google.adk.sessions import InMemorySessionService
from google.adk.runners import Runner
from google.genai import types # For creating message Content/Parts
from utils.agent_call_utils import call_agent_async
from dotenv import load_dotenv
from agents.arxiv_agent import Messenger_Agent
from utils.runner_utils import create_runner, create_session, call_agent_async, run_paper_qa_system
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

async def main():  
    """Example of how to use the utility functions."""  
    # Method 1: Using the convenience function  
    # response = await run_paper_qa_system("Find recent papers about quantum computing")  
    # print(f"Response: {response}")  
      
    # Method 2: Using individual functions for more control  
    runner = await create_runner(agent=sequential_workflow)  
    session_id = await create_session(runner, user_id="researcher")  
      
    questions = [  
        "Giải thích về Qwen3-VL",  
        "Find papers about reinforcement learning in robotics"  
    ]  
      
    for question in questions:  
        response = await call_agent_async(  
            runner=runner,  
            user_id="researcher",  
            session_id=session_id,  
            query=question  
        )  
        # print(f"\nQ: {question}")  
        # print(f"A: {response}")  
  
  
if __name__ == "__main__":  
    asyncio.run(main())