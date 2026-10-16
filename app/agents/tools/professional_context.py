from typing import Any

from google.adk.tools import ToolContext

from app.db.session import SessionLocal
from app.repositories.professional_profile_repository import get_profile


async def get_professional_context(
    tool_context: ToolContext,
) -> dict[str, Any]:
    """Retrieve the authenticated user's saved professional profile."""

    raw_user_id = tool_context.state.get("authenticated_user_id")

    try:
        user_id = int(raw_user_id)
        if user_id <= 0:
            raise ValueError
    except (TypeError, ValueError):
        return {"status": "unauthenticated"}

    async with SessionLocal() as db:
        profile = await get_profile(db, user_id)

        if profile is None:
            return {
                "status": "not_configured",
                "message": "Professional profile information is missing.",
            }

        return {
            "status": "success",
            "profile": {
                "profession": profile.profession,
                "headline": profile.headline,
                "about": profile.about,
                "skills": profile.skills,
                "experience": profile.experience,
                "target_audience": profile.target_audience,
                "marketing_goals": profile.marketing_goals,
            },
        }
