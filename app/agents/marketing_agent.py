# cspell:ignore AGUI
from google.adk.agents import LlmAgent

from ag_ui_adk import AGUIToolset
from instructions import marketing_agent_instructions

marketing_agent = LlmAgent(
    name="marketing_agent",
    description="An agent that helps with marketing tasks and strategies.",
    instruction=marketing_agent_instructions,
    tools=[AGUIToolset()],
    model="gemini-2.5-flash",
)
