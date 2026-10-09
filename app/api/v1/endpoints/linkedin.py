from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.models import User
from app.services.linkedin_service import (
    complete_linkedin_oauth,
    exchange_code_for_access_token,
    get_linkedin_user_info,
    start_linkedin_oauth,
    verify_linkedin_oauth_state,
)

router = APIRouter()


@router.get("/")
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

