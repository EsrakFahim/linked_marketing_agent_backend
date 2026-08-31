from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models import User
from app.schemas.auth import SignUpRequest, UserResponse

router = APIRouter()


@router.post(
    "/signup",
#     response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
async def signup(
    payload: SignUpRequest,
    db: AsyncSession = Depends(get_db),
):
    try:

        result = await db.execute(
            select(User)
            .where(User.email == payload.email)
        )

        existing_user = result.scalar_one_or_none()

        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered",
            )

        new_user = User(
            userName=payload.email.split("@")[0],
            email=payload.email,
            password=payload.password,
            name=payload.full_name,
            role=payload.role,
        )

        db.add(new_user)
        await db.commit()
        await db.refresh(new_user)

        
    except OSError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Error processing signup request: {str(e)}",
        )
