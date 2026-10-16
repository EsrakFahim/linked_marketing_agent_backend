import os

from google.adk.agents import LlmAgent
from google.adk.models.lite_llm import LiteLlm
from google.adk.tools.agent_tool import AgentTool

from app.core.config import settings

os.environ["OPENAI_API_KEY"] = settings.OPENAI_API_KEY

from app.agents.specialists import (
    content_strategy_agent,
    content_writing_agent,
    profile_analyst,
)
from app.agents.tools.linkedin_account import get_connected_linkedin_profile
from app.agents.tools.professional_context import get_professional_context
from app.instructions.instructions import coordinator_instructions

marketing_agent = LlmAgent(
    name="marketing_coordinator",
    model=LiteLlm(model="openai/gpt-4o-mini"),
    description="Coordinates LinkedIn profile analysis and content creation.",
    instruction=coordinator_instructions,
    tools=[
        get_connected_linkedin_profile,
        get_professional_context,
        AgentTool(
            agent=profile_analyst,
        ),
        AgentTool(
            agent=content_strategy_agent,
        ),
        AgentTool(
            agent=content_writing_agent,
        ),
    ],
)
