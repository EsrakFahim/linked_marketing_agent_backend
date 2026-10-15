from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.professional_profile import ProfessionalProfile


async def get_profile(db: AsyncSession, user_id: int) -> ProfessionalProfile | None:
    result = await db.execute(
        select(ProfessionalProfile).where(ProfessionalProfile.user_id == user_id)
    )

    return result.scalar_one_or_none()
