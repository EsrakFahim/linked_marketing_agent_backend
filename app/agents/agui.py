from ag_ui_adk import ADKAgent, add_adk_fastapi_endpoint
from fastapi import HTTPException, Request

from app.agents.marketing_agent import marketing_agent


async def extract_authenticated_state(
    request: Request,
    input_data: dict,
) -> dict:
    user_id = getattr(request.state, "authenticated_user_id", None)

    if user_id is None:
        raise HTTPException(
            status_code=401,
            detail="User not authenticated",
        )

    return {
        "user_id": f"user:{user_id}",
        "authenticated_user_id": user_id,
    }


def register_agents(app):
    agent = ADKAgent(
        adk_agent=marketing_agent,
        app_name="linkedin_marketing_agent",
        use_in_memory_services=True,
    )

    add_adk_fastapi_endpoint(
        app,
        agent,
        path="/ag-ui",
        extract_authenticated_state=extract_authenticated_state,
    )
