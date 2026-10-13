import os

from ag_ui_adk import AGUIToolset
from google.adk.agents import LlmAgent

from app.agents.tools.content_strategy import create_content_strategy
from app.agents.tools.linkedin_account import get_connected_linkedin_profile
from app.agents.tools.profile import analyze_linkedin_profile
from app.core.config import settings
from app.instructions import marketing_agent_instructions

os.environ["GOOGLE_API_KEY"] = settings.GOOGLE_API_KEY
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "FALSE"

marketing_agent = LlmAgent(
    name="marketing_agent",
    description="An agent that helps with marketing tasks and strategies.",
    instruction=marketing_agent_instructions,
    tools=[
        create_content_strategy,
        get_connected_linkedin_profile,
        analyze_linkedin_profile,
        AGUIToolset(),
    ],
    model="gemini-2.5-flash",
)
