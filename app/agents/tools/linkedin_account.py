from datetime import datetime, timezone
from typing import Any

import httpx
from google.adk.tools import ToolContext

from app.db.session import SessionLocal
from app.repositories.linkedin_repository import get_linkedin_connection_by_user_id
from app.services.linkedin_service import get_linkedin_user_info


async def get_connected_linkedin_profile(
    tool_context: ToolContext,
) -> dict[str, Any]:
    """Get the authenticated workspace user's connected LinkedIn identity.

    Use when the user asks which LinkedIn account is connected,
    or requests their LinkedIn account name or email.
    """

    raw_user_id = tool_context.state.get("authenticated_user_id")

    if raw_user_id is None:
        return {
            "status": "unauthenticated",
            "message": "Authenticated user ID not found in tool context state.",
        }

    try:
        user_id = int(raw_user_id)

        if user_id <= 0:
            raise ValueError()
    except (ValueError, TypeError):
        return {
            "status": "invalid_user_id",
            "message": f"Invalid authenticated user ID: {raw_user_id}",
        }

    async with SessionLocal() as db:
        connection = await get_linkedin_connection_by_user_id(
            db,
            user_id=user_id,
        )

        if connection is None:
            return {
                "status": "not_connected",
                "message": "No LinkedIn connection found for the authenticated user.",
            }

        expires_at = connection.expires_at

        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)

        if expires_at <= datetime.now(timezone.utc):
            return {
                "status": "token_expired",
                "message": "The LinkedIn access token has expired. Please reconnect your LinkedIn account.",
            }

        access_token = connection.access_token

        try:
            profile = await get_linkedin_user_info(access_token)
        except (httpx.HTTPError, ValueError):
            return {
                "status": "error_fetching_profile",
                "message": "An error occurred while fetching the LinkedIn profile information.",
            }

        return {
            "status": "connected",
            "profile": {
                "id": profile.get("sub"),
                "name": profile.get("name"),
                "email": profile.get("email"),
                "picture": profile.get("picture"),
                "headline": profile.get("headline"),
                "skills": profile.get("skills"),
                "about": profile.get("about"),
            },
        }
