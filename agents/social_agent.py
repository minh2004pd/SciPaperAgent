from google.adk.agents import LlmAgent
from google.adk.tools import FunctionTool
from tools.facebook_tool import post_paper_to_facebook
from prompts.arxiv_prompt import SOCIAL_AGENT_INSTRUCTION

social_agent = LlmAgent(
    name="SocialMediaManager",
    model="gemini-2.5-flash",
    instruction=SOCIAL_AGENT_INSTRUCTION,
    description="Quản lý đăng bài lên mạng xã hội (Facebook)",
    tools=[
        FunctionTool(func=post_paper_to_facebook)
    ]
)
