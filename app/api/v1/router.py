from fastapi import APIRouter

from app.api.v1.endpoints import auth

router = APIRouter(
      prefix="/api/v1",
)


# Include your API endpoints here
router.include_router(
      auth.router,
      prefix="/auth",
      tags=["Authentication"]
)