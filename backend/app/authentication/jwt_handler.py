"""JWT token creation and validation."""

import hashlib
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

from jose import JWTError, jwt

from app.config import get_settings

settings = get_settings()


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def create_access_token(subject: str | uuid.UUID, extra_claims: Optional[dict[str, Any]] = None) -> str:
    """Create a short-lived access token."""
    expire = _utcnow() + timedelta(minutes=settings.access_token_expire_minutes)
    payload = {
        "sub": str(subject),
        "exp": expire,
        "iat": _utcnow(),
        "type": "access",
    }
    if extra_claims:
        payload.update(extra_claims)
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def create_refresh_token(subject: str | uuid.UUID) -> tuple[str, datetime]:
    """Create a long-lived refresh token and its expiry."""
    expire = _utcnow() + timedelta(days=settings.refresh_token_expire_days)
    payload = {
        "sub": str(subject),
        "exp": expire,
        "iat": _utcnow(),
        "type": "refresh",
        "jti": str(uuid.uuid4()),
    }
    token = jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
    return token, expire


def decode_token(token: str) -> dict[str, Any]:
    """Decode and validate a JWT token."""
    return jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])


def hash_refresh_token(token: str) -> str:
    """Hash refresh token for secure storage."""
    return hashlib.sha256(token.encode()).hexdigest()


def verify_token_type(payload: dict[str, Any], expected_type: str) -> bool:
    """Ensure token has the expected type claim."""
    return payload.get("type") == expected_type


class TokenValidationError(Exception):
    """Raised when token validation fails."""

    pass


def get_subject_from_token(token: str, expected_type: str) -> uuid.UUID:
    """Extract and validate user ID from token."""
    try:
        payload = decode_token(token)
        if not verify_token_type(payload, expected_type):
            raise TokenValidationError("Invalid token type")
        subject = payload.get("sub")
        if not subject:
            raise TokenValidationError("Missing subject")
        return uuid.UUID(subject)
    except (JWTError, ValueError) as exc:
        raise TokenValidationError("Invalid token") from exc
