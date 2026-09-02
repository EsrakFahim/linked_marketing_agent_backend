from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token, hash_password, verify_password
from app.db.session import get_db
from app.models import User
from app.schemas.auth import (
    ForgetPasswordRequest,
    LogoutRequest,
    SignInRequest,
    SignUpRequest,
    SuccessResponse,
    UserResponse,
)

router = APIRouter()


@router.post(
    "/signup",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
async def signup(
    payload: SignUpRequest,
    db: AsyncSession = Depends(get_db),
):
    try:
        result = await db.execute(select(User).where(User.email == payload.email))

        existing_user = result.scalar_one_or_none()

        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered",
            )

        user_password_hash = hash_password(payload.password)

        new_user = User(
            userName=payload.email.split("@")[0]
            + ""
            + str(payload.email.split("@")[1].split(".")[0]),
            email=payload.email,
            password=user_password_hash,
            name=payload.full_name,
            role=payload.role,
        )

        db.add(new_user)
        await db.commit()
        await db.refresh(new_user)

        return {
            "id": new_user.id,
            "email": new_user.email,
        }

    except OSError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Error processing signup request: {str(e)}",
        )


@router.post(
    "/login",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
)
async def login(payload: SignInRequest, db: AsyncSession = Depends(get_db)):
    try:
        if not payload.email or not payload.password:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email and password are required",
            )

        result = await db.execute(select(User).where(User.email == payload.email))
        user = result.scalar_one_or_none()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password",
            )

        if not verify_password(payload.password, user.password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password",
            )

        access_token = create_access_token(user_id=user.id)

        return {
            "id": user.id,
            "email": user.email,
            "access_token": access_token,
            "refresh_token": access_token,
            "token_type": "bearer",
        }

    except OSError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Error processing login request: {str(e)}",
        )


@router.post(
    "/forget-password",
    status_code=status.HTTP_200_OK,
    response_model=SuccessResponse,
)
async def forget_password(
    payload: ForgetPasswordRequest,
    db: AsyncSession = Depends(get_db),
):
    try:

        if (
            not payload.email
            or not payload.password
            or not payload.confirm_password
            or not payload.new_password
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email, password, confirm password, and new password are required",
            )

        if payload.password != payload.confirm_password:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Password and confirm password do not match",
            )

        user_result = await db.execute(select(User).where(User.email == payload.email))

        user = user_result.scalar_one_or_none()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )

        user_password_verify = verify_password(payload.password, user.password)

        if not user_password_verify:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid current password",
            )

        if payload.password == payload.new_password:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="New password must be different from the current password",
            )

        user.password = hash_password(payload.new_password)
        await db.commit()

        return {
            "message": "Password updated successfully",
        }

    except OSError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Error processing forget password request: {str(e)}",
        )


@router.post(
    "/logout",
    status_code=status.HTTP_200_OK,
    response_model=SuccessResponse,
)
async def logout(payload: LogoutRequest, db: AsyncSession = Depends(get_db)):
    try:
        if not payload.email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email is required",
            )

        return {
            "message": "Logout successful",
        }

    except OSError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Error processing logout request: {str(e)}",
        )



# @router.get(
#     "/me",
#     response_model=UserResponse,
#     status_code=status.HTTP_200_OK,
# )
# async def get_current_user(
#     db: AsyncSession = Depends(get_db)
# ):
#     try:




#     except OSError as e:
#         raise HTTPException(
#             status_code=status.HTTP_400_BAD_REQUEST,
#             detail=f"Error processing get current user request: {str(e)}",
#         )