import os

from google.adk.agents import SequentialAgent

from app.agents.specialists import (
    content_strategy_agent,
    content_writing_agent,
    profile_analyst,
)
from app.core.config import settings

os.environ["GOOGLE_API_KEY"] = settings.GOOGLE_API_KEY
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "FALSE"

marketing_agent = SequentialAgent(
    name="marketing_agent",
    description=(
        "Runs LinkedIn profile analysis, "
        "content strategy and content writing "
        "in a fixed sequence."
    ),
    sub_agents=[
        profile_analyst,
        content_strategy_agent,
        content_writing_agent,
    ],
)
