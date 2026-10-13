from google.adk.agents import LlmAgent

from app.instructions.instructions import content_writing_agent_instructions

content_writing_agent = LlmAgent(
    name="kuchu_puchu_content_writer",
    description="LinkedIn content writing specialist",
    model="gemini-3.5-flash",
    instruction=content_writing_agent_instructions,
    output_key="kuchu_puchu_content_writing",
)
