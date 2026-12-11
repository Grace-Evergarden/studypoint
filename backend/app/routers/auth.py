import hmac
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.dependencies import Config, DB
from app.exceptions import APIError, errors
from app.models import User
from app.schemas import Account, Login, Registration, Token
from app.security import dummy_hash, issue_token, password_hash, unauthorized

from app.services.monitoring import EventSink, get_event_sink, record_event

router = APIRouter(prefix="/auth")


@router.post("/register", status_code=201, response_model=Account, responses=errors(409, 422))
def register(body: Registration, session: DB):
    user = User(email=body.email.lower(), password_hash=password_hash.hash(body.password))
    session.add(user)
    try:
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        if getattr(getattr(exc.orig, "diag", None), "constraint_name", None) == "uq_users_email":
            raise APIError(409, "EMAIL_ALREADY_REGISTERED", "Email is already registered.") from None
        raise
    return user


@router.post("/login", response_model=Token, responses=errors(401, 422))
def login(
    body: Login, session: DB, settings: Config,
    sink: Annotated[EventSink, Depends(get_event_sink)],
):
    user = session.scalar(select(User).where(User.email == body.email.lower()))
    valid = password_hash.verify(body.password, user.password_hash if user else dummy_hash)
    if user is None or not valid:
        account_key = hmac.digest(
            settings.jwt_secret_key.get_secret_value().encode(),
            b"login-monitoring:" + body.email.lower().encode(),
            "sha256",
        ).hex()
        record_event(sink, "login_failure", False, account_key=account_key,
                     error_code="INVALID_CREDENTIALS")
        raise unauthorized()
    token, seconds = issue_token(user.id, settings)
    return Token(access_token=token, expires_in=seconds)
