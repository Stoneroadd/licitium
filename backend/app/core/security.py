from __future__ import annotations

import secrets
from datetime import UTC, datetime, timedelta

import bcrypt
from jose import JWTError, jwt

from app.core.config import get_settings

settings = get_settings()

ALGORITHM = "HS256"

ROLE_ALIASES: dict[str, str] = {
    "ADMIN": "admin",
    "DIRECTOR_COMERCIAL": "director_comercial",
    "ANALISTA": "analista",
    "INVITADO": "viewer",
}


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt(rounds=settings.bcrypt_rounds)).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except ValueError:
        return False


def create_access_token(data: dict) -> str:
    payload = data.copy()
    payload.update(
        {
            "exp": datetime.now(UTC) + timedelta(minutes=settings.access_token_expire_minutes),
            "iat": datetime.now(UTC),
            "type": "access",
            "jti": secrets.token_hex(16),
        }
    )
    return jwt.encode(payload, settings.secret_key, algorithm=ALGORITHM)


def create_refresh_token(data: dict) -> str:
    payload = data.copy()
    payload.update(
        {
            "exp": datetime.now(UTC) + timedelta(days=settings.refresh_token_expire_days),
            "iat": datetime.now(UTC),
            "type": "refresh",
            "jti": secrets.token_hex(16),
        }
    )
    return jwt.encode(payload, settings.refresh_secret_key, algorithm=ALGORITHM)


def verify_access_token(token: str) -> dict | None:
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[ALGORITHM])
        if payload.get("type") != "access":
            return None
        return payload
    except JWTError:
        return None


def verify_refresh_token(token: str) -> dict | None:
    try:
        payload = jwt.decode(token, settings.refresh_secret_key, algorithms=[ALGORITHM])
        if payload.get("type") != "refresh":
            return None
        return payload
    except JWTError:
        return None
