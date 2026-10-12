from fastapi import Request
from fastapi.responses import JSONResponse
from sqlalchemy import select

from app.core.security import decode_token
from app.db.session import SessionLocal
from app.models import User


async def agui_auth_middleware(
    request: Request,
    call_next,
):
    path = request.url.path
    if path != "/ag-ui" and not path.startswith("/ag-ui"):
        return await call_next(request)

    authorization = request.headers.get("Authorization", "")
    scheme, _, token = authorization.partition(" ")

    if scheme.lower() != "bearer" or not token.split():
        return JSONResponse(
            status_code=401,
            content={"detail": "Invalid authorization header"},
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        payload = decode_token(token)

        if payload.get("type") != "access":
            raise ValueError("Invalid token type")

        user_id = int(payload["sub"])

        if user_id <= 0:
            raise ValueError("Invalid user ID")
    except (ValueError, KeyError, TypeError):
        return JSONResponse(
            {
                "detail": "Invalid token",
            },
            status_code=401,
            headers={"WWW-Authenticate": "Bearer"},
        )

    async with SessionLocal() as db:
        result = await db.execute(select(User).where(User.id == user_id))

        user = result.scalar_one_or_none()

        if not user:
            return JSONResponse(
                {
                    "detail": "User not found",
                },
                status_code=401,
                headers={"WWW-Authenticate": "Bearer"},
            )

        request.state.authenticated_user_id = user_id

        response = await call_next(request)

        return response
