import secrets
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode

import httpx
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.repositories.linkedin_repository import create_oauth_state, get_oauth_state

LINKEDIN_AUTH_URL = "https://www.linkedin.com/oauth/v2/authorization"
LINKEDIN_TOKEN_URL = "https://www.linkedin.com/oauth/v2/accessToken"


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
