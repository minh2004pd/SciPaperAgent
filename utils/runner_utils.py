import asyncio  
from typing import Optional, List  
from google.adk.runners import InMemoryRunner  
from google.adk.sessions import InMemorySessionService  
from google.genai import types  
from google.adk.agents.run_config import RunConfig  
async def create_runner(  
    agent=None,  
    app_name: str = "paper_qa_app"  
) -> InMemoryRunner:  
    """Create and configure an InMemoryRunner for the agent."""
    if agent is None:
        from agents.arxiv_agent import Messenger_Agent
        agent = Messenger_Agent
        
    return InMemoryRunner(  
        agent=agent,  
        app_name=app_name,  
    )  

async def create_session(  
    runner: InMemoryRunner,  
    app_name: str = "paper_qa_app",  
    user_id: str = "user_1",  
    session_id: Optional[str] = None  
) -> str:  
    """Create a session and return the session ID."""  
    session = await runner.session_service.create_session(  
        app_name=app_name,  
        user_id=user_id,  
        session_id=session_id  
    )  
    return session.id 

async def call_agent_async(runner, user_id, session_id, query: str):  
    """Sends a query to the agent and prints the final response."""  
    print(f"\n>>> User Query: {query}")  
  
    # Prepare the user's message in ADK format  
    content = types.Content(role='user', parts=[types.Part(text=query)])  
  
    final_response_text = "Agent did not produce a final response."  # Default  
  
    # Key Concept: run_async executes the agent logic and yields Events.  
    # We iterate through events to find the final answer.  
    async for event in runner.run_async(  
        user_id=user_id,   
        session_id=session_id,   
        new_message=content  
    ):  
        # Key Concept: is_final_response() marks the concluding message for the turn.  
        if event.is_final_response():  
            if event.content and event.content.parts:  
                # Assuming text response in the first part  
                final_response_text = event.content.parts[0].text  
            elif event.actions and event.actions.escalate:  
                # Handle potential errors/escalations  
                final_response_text = f"Agent escalated: {event.error_message or 'No specific message.'}"  
            # break  # Stop processing events once the final response is found  
  
    print(f"<<< Agent Response: {final_response_text}")  
    return final_response_text 

async def run_paper_qa_system(prompt: str) -> str:  
    """Convenience function to run the complete paper QA system."""  
    runner = await create_runner()  
    session_id = await create_session(runner)  
      
    return await call_agent_async(  
        runner=runner,  
        user_id="user_1",  
        session_id=session_id,  
        query=prompt  
    )  