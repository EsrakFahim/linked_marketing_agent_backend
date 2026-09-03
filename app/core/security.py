from datetime import datetime, timedelta
from uuid import uuid4

import jwt
from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash

from app.core.config import settings

password_hasher = PasswordHash.recommended()


jwt_secret_key = settings.JWT_SECRET_KEY
jwt_algorithm = settings.JWT_ALGORITHM
access_token_expiration_minutes = settings.ACCESS_TOKEN_EXPIRE_MINUTES
refresh_token_expiration_days = settings.REFRESH_TOKEN_EXPIRE_DAYS


def hash_password(password: str) -> str:
    """Hash a password using the recommended hashing algorithm."""
    return password_hasher.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    """Verify a password against a hashed password."""
    return password_hasher.verify(password, hashed_password)


def create_access_token(
    user_id: int,
) -> str:
    """Create a JWT access token."""
    expiration = datetime.utcnow() + timedelta(minutes=access_token_expiration_minutes)
    payload = {
        "type": "access",
        "sub": str(user_id),
        "exp": expiration,
        "jti": str(uuid4()),
    }
    return jwt.encode(payload, jwt_secret_key, algorithm=jwt_algorithm)


def create_refresh_token(
    user_id: int,
) -> str:
    """Create a JWT refresh token."""
    expiration = datetime.utcnow() + timedelta(days=refresh_token_expiration_days)
    payload = {
        "type": "refresh",
        "sub": str(user_id),
        "exp": expiration,
        "jti": str(uuid4()),
    }
    return jwt.encode(payload, jwt_secret_key, algorithm=jwt_algorithm)


def decode_token(token: str) -> dict:
    """Decode a JWT token and return its payload."""
    try:
        payload = jwt.decode(token, jwt_secret_key, algorithms=[jwt_algorithm])
        return payload
    except InvalidTokenError as e:
        raise ValueError(f"Invalid token: {str(e)}")

