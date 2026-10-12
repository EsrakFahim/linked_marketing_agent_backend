from fastapi import Request
from fastapi.responses import JSONResponse
from httpcore import request
from sqlalchemy import select

from app.agents.identity import authenticated_user_id
from app.core.security import decode_token
from app.db.session import SessionLocal
from app.models import User


def unauthorized(message: str):
    return JSONResponse(
        status_code=401,
        content={"detail": message},
        headers={"WWW-Authenticate": "Bearer"},
    )


async def agui_auth_middleware(request: Request, call_next):
    path = request.url.path

    protected = (
    path == "/ag-ui"
    or path.startswith("/ag-ui/")
    or path == "/agents/state"
)

    if not protected:
      return await call_next(request)

    authorization = request.headers.get("Authorization", "")
    scheme, _, token = authorization.partition(" ")

    if scheme.lower() != "bearer" or not token.strip():
        return unauthorized("Missing bearer access token")

    try:
        payload = decode_token(token.strip())

        if payload.get("type") != "access":
            raise ValueError("Invalid token type")

        user_id = int(payload["sub"])

        if user_id <= 0:
            raise ValueError("Invalid user ID")

    except (ValueError, KeyError, TypeError):
        return unauthorized("Invalid or expired access token")

    # Keep database connections short-lived.
    async with SessionLocal() as db:
        result = await db.execute(select(User.id).where(User.id == user_id))
        existing_user_id = result.scalar_one_or_none()

    if existing_user_id is None:
        return unauthorized("User not found")

    request.state.authenticated_user_id = existing_user_id

    context_token = authenticated_user_id.set(existing_user_id)

    try:
        return await call_next(request)
    finally:
        authenticated_user_id.reset(context_token)
