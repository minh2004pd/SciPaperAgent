from google.adk.agents import LlmAgent, SequentialAgent
from agents.social_agent import social_agent  
from prompts.arxiv_prompt import (  
    PAPER_SEARCHER_INSTRUCTION,  
    PAPER_SYNTHESIZER_INSTRUCTION,  
)
from google.adk.tools import FunctionTool
from tools.arxiv_tool import search_papers
from agents.social_agent import social_agent

# Agent chuyên tìm kiếm papers  
paper_searcher = LlmAgent(  
    name="PaperSearcher",  
    model="gemini-2.5-flash",  
    instruction=PAPER_SEARCHER_INSTRUCTION,  
    description="Tìm kiếm papers và thông tin cần thiết sử dụng hybrid search và graph database",  
    tools=[  
        FunctionTool( 
            func=search_papers
        )
    ],  
    output_key="search_results"  
)

# Agent chuyên tổng hợp và trả lời  
paper_synthesizer = LlmAgent(  
    name="PaperSynthesizer",   
    model="gemini-2.5-flash",  
    instruction=PAPER_SYNTHESIZER_INSTRUCTION,  
    description="Tổng hợp thông tin từ đã tìm kiếm và trả lời câu hỏi",  
    output_key="final_answer"  
)

messenger_agent = SequentialAgent(
    name="PaperWorkflow",
    description="Tìm kiếm và tổng hợp thông tin papers (các bài báo khoa học) theo thứ tự.",
    sub_agents=[paper_searcher, paper_synthesizer]
)

# root agent dùng để trả lời tin nhắn qua messenger hoặc tự động viết caption đăng bài
Root_Agent = LlmAgent(
    name="RootAgent",
    model="gemini-2.5-flash",
    instruction="Agent chính để tìm kiếm, tổng hợp thông tin và trả lời tin nhắn qua messenger hoặc tự động viết caption đăng bài.",
    sub_agents=[messenger_agent, social_agent]
)