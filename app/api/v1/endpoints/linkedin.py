from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.models import User
from app.services.linkedin_service import (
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
    oauth_state = await verify_linkedin_oauth_state(db, state)

    token_data = await exchange_code_for_access_token(code)

    user_info = await get_linkedin_user_info(token_data["access_token"])

    # if user_info.get("id") != str(oauth_state.user_id):
    #     raise ValueError("User ID mismatch between LinkedIn and our system")

    return {
        "message": "LinkedIn access token received successfully",
        "user_id": oauth_state.user_id,
        "token_received": bool(token_data.get("access_token")),
        "expires_in": token_data.get("expires_in"),
        "user_info": user_info,
    }

