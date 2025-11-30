from google.adk.agents.llm_agent import Agent
from tools.weather_tool import get_weather

AGENT_MODEL = 'gemini-2.5-flash'

weather_agent = Agent(
    model=AGENT_MODEL,
    name='weather_agent',
    description="Provides weather information for a specified city.",
    instruction="You are a helpful assistant that provides weather information for cities. Use the 'get_weather' tool for this purpose.",
    tools=[get_weather],
)

print(f"Agent name: {weather_agent.name} ------ Using model: {weather_agent.model}")