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

    if profile is None:
        profile = ProfessionalProfile(user_id=current_user.id)
        db.add(profile)

    changes = profile_update.model_dump(exclude_unset=True)

    for field in ("skills", "experience", "marketing_goals"):
        if field in changes and changes[field] is None:
            raise HTTPException(
                status_code=422,
                detail=f"{field} cannot be null",
            )

    for field, value in changes.items():
        setattr(profile, field, value)

    try:
        await db.commit()
        await db.refresh(profile)
    except Exception:
        await db.rollback()
        raise

    return profile
