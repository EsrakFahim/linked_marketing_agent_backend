from google.adk.agents import LlmAgent
from google.adk.models.lite_llm import LiteLlm

from app.instructions.instructions import content_writing_agent_instructions

content_writing_agent = LlmAgent(
    name="kuchu_puchu_content_writer",
    description="LinkedIn content writing specialist",
    model=LiteLlm(
        model="groq/openai/gpt-oss-120b",
        reasoning_effort="none",
    ),
    instruction=content_writing_agent_instructions,
    output_key="kuchu_puchu_content_writing",
)
