import secrets
from datetime import datetime, timedelta, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.linkedin_repository import create_oauth_state


async def start_linkedin_oauth(
    db: AsyncSession,
    user_id: int,
) -> str:
    try:
        state = secrets.token_urlsafe(32)
        expires_at = datetime.now(timezone.utc) + timedelta(minutes=10)
        new_oauth_state = await create_oauth_state(
            db=db,
            user_id=user_id,
            state=state,
            expires_at=expires_at
        )

        return new_oauth_state.state
    except Exception:
        await db.rollback()
        raise
