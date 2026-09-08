import secrets
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.repositories.linkedin_repository import create_oauth_state

LINKEDIN_AUTH_URL = "https://www.linkedin.com/oauth/v2/authorization"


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
