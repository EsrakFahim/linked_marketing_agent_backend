from ag_ui_adk import ADKAgent, add_adk_fastapi_endpoint

from app.agents.marketing_agent import marketing_agent


def register_agents(app):
    agent = ADKAgent(
        adk_agent=marketing_agent,
        app_name="linkedin_marketing_agent",
        user_id="demo_user",
        use_in_memory_services=True,
    )

    add_adk_fastapi_endpoint(app, agent,path="/ag-ui")
