import secrets
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode

import httpx
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.repositories.linkedin_repository import (
    create_oauth_state,
    get_oauth_state,
    mark_oauth_state_used,
    upsert_linkedin_connection,
)

LINKEDIN_AUTH_URL = "https://www.linkedin.com/oauth/v2/authorization"
LINKEDIN_TOKEN_URL = "https://www.linkedin.com/oauth/v2/accessToken"
LINKEDIN_USER_INFO_URL = "https://api.linkedin.com/v2/userinfo"


async def start_linkedin_oauth(
    db: AsyncSession,
    user_id: int,
) -> str:
    state = secrets.token_urlsafe(32)

    expires_at = datetime.now(timezone.utc) + timedelta(minutes=10)

    await create_oauth_state(db=db, user_id=user_id, state=state, expires_at=expires_at)

    params = {
        "response_type": "code",
        "client_id": settings.LINKEDIN_CLIENT_ID,
        "redirect_uri": settings.LINKEDIN_REDIRECT_URI,
        "state": state,
        "scope": settings.LINKEDIN_SCOPES,
    }

    auth_url = f"{LINKEDIN_AUTH_URL}?{urlencode(params)}"

    return auth_url


async def verify_linkedin_oauth_state(db: AsyncSession, state: str):
    oauth_state = await get_oauth_state(db, state)

    if not oauth_state:
        raise ValueError("Invalid state parameter")

    if oauth_state.expires_at < datetime.now(timezone.utc):
        raise ValueError("State parameter has expired")

    if oauth_state.used_at is not None:
        raise ValueError("State parameter has already been used")

    return oauth_state


async def exchange_code_for_access_token(code: str) -> dict:

    data = {
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": settings.LINKEDIN_REDIRECT_URI,
        "client_id": settings.LINKEDIN_CLIENT_ID,
        "client_secret": settings.LINKEDIN_CLIENT_SECRET,
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(LINKEDIN_TOKEN_URL, data=data)

        response.raise_for_status()

        return response.json()


async def get_linkedin_user_info(access_token: str) -> dict:
    try:
        headers = {
            "Authorization": f"Bearer {access_token}",
            "X-Restli-Protocol-Version": "2.0.0",
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(
                LINKEDIN_USER_INFO_URL,
                headers=headers,
            )

            response.raise_for_status()


            print("LinkedIn user info response:", response.json())  # Debugging line

            return response.json()

    except httpx.HTTPStatusError as e:
        raise ValueError(f"Failed to fetch user info: {e.response.text}") from e


async def complete_linkedin_oauth(
    db: AsyncSession,
    code: str,
    state: str,
):
    oauth_state = await verify_linkedin_oauth_state(db, state)

    token_data = await exchange_code_for_access_token(code)
    access_token = token_data["access_token"]

    user_info = await get_linkedin_user_info(access_token)

    linkedin_member_id = user_info["sub"]

    expires_in = int(token_data["expires_in"])
    expires_at = datetime.now(timezone.utc) + timedelta(seconds=expires_in)

    await mark_oauth_state_used(db, oauth_state)

    connection = await upsert_linkedin_connection(
        db=db,
        user_id=oauth_state.user_id,
        linkedin_member_id=linkedin_member_id,
        access_token=access_token,
        expires_at=expires_at,
        scopes=token_data.get("scope") or settings.LINKEDIN_SCOPES,
    )

    await db.commit()
    await db.refresh(connection)

    return {
        "connection": True,
        "user_id": connection.user_id,
        "linkedin_member_id": connection.linkedin_member_id,
        "expires_at": connection.expires_at,
    }
