from fastapi import APIRouter

from app.api.v1.endpoints import auth, linkedin, professional_profile

router = APIRouter(
    prefix="/api/v1",
)


# Include your API endpoints here
router.include_router(auth.router, prefix="/auth", tags=["Authentication"])

router.include_router(linkedin.router, prefix="/linkedin", tags=["Social Connect"])


router.include_router(
    professional_profile.router,
    prefix="/professional-profile",
    tags=["Professional Profile"],
)
