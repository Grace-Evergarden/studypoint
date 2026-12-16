from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

from app.config import Settings
from app.exceptions import APIError

password_hash = PasswordHash.recommended()
dummy_hash = password_hash.hash("dummy password for unknown accounts")


def unauthorized() -> APIError:
    return APIError(
        401, "INVALID_CREDENTIALS", "Invalid or missing credentials.",
        {"WWW-Authenticate": "Bearer"},
    )


def issue_token(user_id: int, settings: Settings) -> tuple[str, int]:
    seconds = settings.jwt_access_token_expire_minutes * 60
    token = jwt.encode(
        {"sub": str(user_id), "exp": datetime.now(timezone.utc) + timedelta(seconds=seconds)},
        settings.jwt_secret_key.get_secret_value(),
        algorithm="HS256",
    )
    return token, seconds


def token_subject(token: str, settings: Settings) -> int:
    try:
        claims = jwt.decode(
            token, settings.jwt_secret_key.get_secret_value(), algorithms=["HS256"],
            options={"require": ["sub", "exp"]},
        )
        user_id = int(claims["sub"])
        if not 0 < user_id <= 2_147_483_647 or str(user_id) != claims["sub"]:
            raise ValueError
        return user_id
    except (jwt.PyJWTError, ValueError, TypeError, OverflowError):
        raise unauthorized() from None
