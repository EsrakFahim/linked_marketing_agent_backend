from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.dependencies import get_current_user
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.db.session import get_db
from app.models import RefreshSession, User
from app.schemas.auth import (
    ForgetPasswordRequest,
    LogoutRequest,
    RefreshTokenRequest,
    SignInRequest,
    SignUpRequest,
    SignUpResponse,
    SuccessResponse,
    UserProfileResponse,
    UserResponse,
)

router = APIRouter()


@router.post(
    "/signup",
    response_model=SignUpResponse,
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
        refresh_token = create_refresh_token(user_id=user.id)

        # store the refresh token in the database
        new_refresh_session = RefreshSession(
            user_id=user.id,
            token_id=decode_token(refresh_token).get("jti"),
            expires_at=datetime.now(timezone.utc)
            + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
        )

        if not new_refresh_session:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Something went wrong Please try again later",
            )

        db.add(new_refresh_session)
        await db.commit()
        await db.refresh(new_refresh_session)

        return {
            "id": user.id,
            "email": user.email,
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
        }

    except OSError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Error processing login request: {str(e)}",
        )


@router.post(
    "/change-password",
    status_code=status.HTTP_200_OK,
    response_model=SuccessResponse,
)
async def change_password(
    payload: ForgetPasswordRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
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

        if payload.email != current_user.email:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot change another user's password",
            )

        user = current_user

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
        token_payload = payload.refresh_token
        decoded_payload = decode_token(token_payload)

        if decoded_payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type",
            )

        user_id = decoded_payload.get("sub")
        token_id = decoded_payload.get("jti")

        result = await db.execute(
            select(RefreshSession).where(
                and_(
                    RefreshSession.user_id == user_id,
                    RefreshSession.token_id == token_id,
                )
            )
        )

        refresh_session = result.scalar_one_or_none()

        if not refresh_session:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token",
            )

        if refresh_session.revoked is not None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token has already been revoked",
            )

        refresh_session.revoked = datetime.now(timezone.utc)

        await db.commit()
        return {
            "message": "Refresh token revoked successfully",
        }

    except OSError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Error processing logout request: {str(e)}",
        )


@router.get(
    "/me",
    response_model=UserProfileResponse,
    status_code=status.HTTP_200_OK,
)
async def get_current_user(
    current_user: User = Depends(get_current_user),
):
    try:
        return {
            "id": current_user.id,
            "email": current_user.email,
            "username": current_user.userName,
            "name": current_user.name,
            "role": current_user.role,
        }

    except OSError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Error processing get current user request: {str(e)}",
        )


@router.post(
    "/refresh-token",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
)
async def refresh_token(
    payload: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db),
):
    try:

        token_payload = payload.refresh_token
        decoded_payload = decode_token(token_payload)

        if decoded_payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type",
            )

        user_id = decoded_payload.get("sub")
        token_id = decoded_payload.get("jti")

        result = await db.execute(
            select(RefreshSession).where(
                and_(
                    RefreshSession.user_id == user_id,
                    RefreshSession.token_id == token_id,
                )
            )
        )
        refresh_session = result.scalar_one_or_none()
        now = datetime.now(timezone.utc)

        if not refresh_session:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token",
            )

        if refresh_session.revoked is not None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token has been revoked",
            )

        if refresh_session.expires_at < now:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token has expired",
            )

        user_result = await db.execute(select(User).where(User.id == user_id))
        user = user_result.scalar_one_or_none()
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
            )

        refresh_session.revoked = now

        access_token = create_access_token(user_id=user_id)
        refresh_token = create_refresh_token(user_id=user_id)

        new_refresh_session = RefreshSession(
            user_id=user_id,
            token_id=decode_token(refresh_token).get("jti"),
            expires_at=datetime.now(timezone.utc) + timedelta(days=7),
        )

        db.add(new_refresh_session)
        await db.commit()

        return {
            "id": user_id,
            "email": user.email,
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
        }

    except OSError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Error processing refresh token request: {str(e)}",
        )
