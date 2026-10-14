from google.adk.agents import LlmAgent
from google.adk.models.lite_llm import LiteLlm

from app.agents.tools.linkedin_account import get_connected_linkedin_profile
from app.agents.tools.profile import analyze_linkedin_profile
from app.instructions.instructions import profile_analysis_agent_instructions

profile_analyst = LlmAgent(
    name="Kuchu_Puchu",
    model=LiteLlm(
        model="groq/openai/gpt-oss-120b",
        reasoning_effort="none",
    ),
    description="LinkedIn profile optimization specialist",
    instruction=profile_analysis_agent_instructions,
    tools=[get_connected_linkedin_profile, analyze_linkedin_profile],
    output_key="kuchu_puchu_profile_analysis",
)
