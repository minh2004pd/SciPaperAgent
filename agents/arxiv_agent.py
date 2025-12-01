from google.adk.agents import LlmAgent, SequentialAgent  
from prompts.arxiv_prompt import (  
    PAPER_SEARCHER_INSTRUCTION,  
    PAPER_SYNTHESIZER_INSTRUCTION,  
    ROOT_AGENT_INSTRUCTION  
)
from google.adk.tools import FunctionTool
from tools.arxiv_tool import search_papers

# Agent chuyên tìm kiếm papers  
paper_searcher = LlmAgent(  
    name="PaperSearcher",  
    model="gemini-2.5-flash",  
    instruction=PAPER_SEARCHER_INSTRUCTION,  
    description="Tìm kiếm papers sử dụng hybrid search và graph database",  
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
    description="Tổng hợp thông tin từ papers và trả lời câu hỏi",  
    output_key="final_answer"  
)

# Root Agent - PHẢI là LlmAgent theo ADK rules  
root_agent = LlmAgent(  
    name="PaperQACoordinator",  
    model="gemini-2.5-flash",  
    instruction=ROOT_AGENT_INSTRUCTION,  
    description="Điều phối hệ thống hỏi đáp academic papers",  
    sub_agents=[paper_searcher, paper_synthesizer]  
)