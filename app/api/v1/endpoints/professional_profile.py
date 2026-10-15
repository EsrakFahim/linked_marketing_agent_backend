from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.models import ProfessionalProfile, User
from app.repositories.professional_profile_repository import get_profile
from app.schemas.professional_profile import (
    ProfessionalProfileResponse,
    ProfessionalProfileUpdate,
)

router = APIRouter()


@router.get(
    "/me",
    response_model=ProfessionalProfileResponse,
)
async def read_own_profile(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    profile = await get_profile(db, current_user.id)

    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")

    return profile


@router.patch(
    "/me",
    response_model=ProfessionalProfileResponse,
)
async def update_own_profile(
    profile_update: ProfessionalProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    profile = await get_profile(db, current_user.id)

    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")

    db.add(profile)

    for field, value in profile_update.dict(exclude_unset=True).items():
        setattr(profile, field, value)

    await db.commit()
    await db.refresh(profile)

    return profile
