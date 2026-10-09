from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.linkedin_connect import LinkedInConnection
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


async def get_linkedin_connection_by_user_id(
    db: AsyncSession, user_id: int
) -> LinkedInConnection | None:

    result = await db.execute(
        select(LinkedInConnection).where(LinkedInConnection.user_id == user_id)
    )

    result = result.scalar_one_or_none()
    return result


async def upsert_linkedin_connection(
    db: AsyncSession,
    *,
    user_id: int,
    linkedin_member_id: str,
    access_token: str,
    expires_at: datetime,
    scopes: str,
) -> LinkedInConnection:
    try:
        existing_connection = await get_linkedin_connection_by_user_id(db, user_id)

        if existing_connection:
            existing_connection.linkedin_member_id = linkedin_member_id
            existing_connection.access_token = access_token
            existing_connection.expires_at = expires_at
            existing_connection.scope = scopes
            await db.refresh(existing_connection)
            return existing_connection
        else:
            new_connection = LinkedInConnection(
                user_id=user_id,
                linkedin_member_id=linkedin_member_id,
                access_token=access_token,
                expires_at=expires_at,
                scope=scopes,
            )
            db.add(new_connection)
            await db.commit()
            await db.refresh(new_connection)
            return new_connection

    except Exception:
        await db.rollback()
        raise


async def mark_oauth_state_used(
    db: AsyncSession, oauth_state: LinkedinOAuthState
) -> None:
    oauth_state.user_at = datetime.utcnow(timezone.utc)
    await db.flush()
