from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.linkedin_oauth_state import LinkedinOAuthState


async def create_oauth_state(
    db: AsyncSession, user_id: int, state: str, expires_at: datetime
) -> LinkedinOAuthState:

    try:
        new_oauth_state = LinkedinOAuthState(
            user_id=user_id, state=state, expires_at=expires_at
        )
        db.add(new_oauth_state)
        await db.commit()
        await db.refresh(new_oauth_state)
        return new_oauth_state

    except Exception:
        await db.rollback()
        raise


async def get_oauth_state(db: AsyncSession, state: str) -> LinkedinOAuthState | None:

    result = await db.execute(
        select(LinkedinOAuthState).where(LinkedinOAuthState.state == state)
    )
    return result.scalar_one_or_none()