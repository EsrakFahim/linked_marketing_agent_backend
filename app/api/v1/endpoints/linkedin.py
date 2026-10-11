from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.models import User
from app.repositories.linkedin_repository import (
    get_linkedin_connection_by_user_id,
)
from app.services.linkedin_service import (
    complete_linkedin_oauth,
    get_linkedin_user_info,
    start_linkedin_oauth,
)

router = APIRouter()


@router.get("/connect/")
async def linkedin_endpoint(
    db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)
):

    authorization_url = await start_linkedin_oauth(db, user_id=current_user.id)

    return {"authorization_url": authorization_url}


@router.get("/callback")
async def linkedin_callback(
    code: str,
    state: str,
    db: AsyncSession = Depends(get_db),
):
    return await complete_linkedin_oauth(db, code=code, state=state)


@router.get("/connect/me")
async def get_my_linkedin_profile(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    connect = await get_linkedin_connection_by_user_id(db, user_id=current_user.id)

    if not connect:
        raise HTTPException(status_code=404, detail="LinkedIn connection not found")

    expires_at = connect.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if expires_at <= datetime.now(timezone.utc):
        raise HTTPException(status_code=401, detail="LinkedIn access token expired")

    user_info = await get_linkedin_user_info(connect.access_token)

    return {
        "connected": True,
        "profile": {
            "id": user_info.get("sub"),
            "name": user_info.get("name"),
            "given_name": user_info.get("given_name"),
            "family_name": user_info.get("family_name"),
            "picture": user_info.get("picture"),
            "email": user_info.get("email"),
            "email_verified": user_info.get("email_verified"),
        },
    }


@router.get("/connect/status")
async def get_linkedin_connection_status(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Return connection status without exposing OAuth credentials."""
    connection = await get_linkedin_connection_by_user_id(db, user_id=current_user.id)
    if connection is None:
        return {"connected": False, "status": "disconnected"}

    expires_at = connection.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if expires_at <= datetime.now(timezone.utc):
        return {"connected": False, "status": "expired"}

    return {
        "connected": True,
        "status": "connected",
        "expires_at": expires_at.isoformat(),
    }
