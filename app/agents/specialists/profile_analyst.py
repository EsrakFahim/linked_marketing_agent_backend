from google.adk.agents import LlmAgent
from google.adk.models.lite_llm import LiteLlm

from app.agents.tools.linkedin_account import get_connected_linkedin_profile
from app.agents.tools.professional_context import get_professional_context
from app.agents.tools.profile import analyze_linkedin_profile
from app.instructions.instructions import profile_analysis_agent_instructions

profile_analyst = LlmAgent(
    name="Kuchu_Puchu",
    model=LiteLlm(
        model="openai/gpt-4o-mini",
    ),
    description="LinkedIn profile optimization specialist",
    instruction=profile_analysis_agent_instructions,
    tools=[
        get_connected_linkedin_profile,
        get_professional_context,
        analyze_linkedin_profile,
    ],
    output_key="kuchu_puchu_profile_analysis",
)
