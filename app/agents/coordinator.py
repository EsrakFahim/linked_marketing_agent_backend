from google.adk.agents import LlmAgent
from google.adk.models.lite_llm import LiteLlm
from google.adk.tools.agent_tool import AgentTool

from app.agents.specialists import (
    content_strategy_agent,
    content_writing_agent,
    profile_analyst,
)
from app.instructions.instructions import content_strategy_agent_instructions

marketing_agent = LlmAgent(
    name="marketing_coordinator",
    model=LiteLlm(model="openai/gpt-4o-mini"),
    description="Coordinates LinkedIn profile analysis and content creation.",
    instruction=content_strategy_agent_instructions,
    tools=[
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
