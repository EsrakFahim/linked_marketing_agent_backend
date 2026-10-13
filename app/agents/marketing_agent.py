import os

from ag_ui_adk import AGUIToolset
from google.adk.agents import LlmAgent

from app.agents.specialists import (
    content_strategy_agent,
    content_writing_agent,
    profile_analyst,
)
from app.core.config import settings

os.environ["GOOGLE_API_KEY"] = settings.GOOGLE_API_KEY
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "FALSE"

marketing_agent = LlmAgent(
    name="marketing_agent",
    description="An agent that helps with marketing tasks and strategies.",
    sub_agents=[content_strategy_agent, content_writing_agent, profile_analyst],
)
