from google.adk.agents import LlmAgent

from app.agents.tools.content_strategy import create_content_strategy
from app.instructions.instructions import content_strategy_agent_instructions

content_strategy_agent = LlmAgent(
    name="kuchu_puchu_content_strategist",
    description="LinkedIn content strategy specialist",
    model="gemini-2.5-flash",
    instruction=content_strategy_agent_instructions,
    tools=[create_content_strategy],
    output_key="kuchu_puchu_content_strategy",
)
