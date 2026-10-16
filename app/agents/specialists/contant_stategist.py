from google.adk.agents import LlmAgent
from google.adk.models.lite_llm import LiteLlm

from app.agents.tools.content_strategy import create_content_strategy
from app.agents.tools.professional_context import get_professional_context
from app.instructions.instructions import content_strategy_agent_instructions

content_strategy_agent = LlmAgent(
    name="kuchu_puchu_content_strategist",
    description="LinkedIn content strategy specialist",
    model=LiteLlm(
        model="openai/gpt-4o-mini",
    ),
    instruction=content_strategy_agent_instructions,
    tools=[get_professional_context, create_content_strategy],
    output_key="kuchu_puchu_content_strategy",
)
