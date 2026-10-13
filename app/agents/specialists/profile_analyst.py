from google.adk.agents import LlmAgent

from app.agents.tools.linkedin_account import get_connected_linkedin_profile
from app.agents.tools.profile import analyze_linkedin_profile
from app.instructions.instructions import profile_analysis_agent_instructions

profile_analyst = LlmAgent(
    name="Kuchu_Puchu",
    model="gemini-2.5-flash",
    description="LinkedIn profile optimization specialist",
    instruction=profile_analysis_agent_instructions,
    tools=[get_connected_linkedin_profile, analyze_linkedin_profile],
    output_key="kuchu_puchu_profile_analysis",
)
