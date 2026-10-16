from google.adk.agents import LlmAgent
from google.adk.models.lite_llm import LiteLlm

from app.agents.tools.professional_context import get_professional_context
from app.instructions.instructions import content_writing_agent_instructions

content_writing_agent = LlmAgent(
    name="kuchu_puchu_content_writer",
    description="LinkedIn content writing specialist",
    model=LiteLlm(
        model="openai/gpt-4o-mini",
    ),
    instruction=content_writing_agent_instructions,
    tools=[get_professional_context],
    output_key="kuchu_puchu_content_writing",
)
