from datetime import UTC, datetime, timedelta

import jwt

from app.config import settings
from app.schemas.tokens import AccessTokenPayload, RefreshTokenPayload, TokenPair
from app.schemas.users import UserSchema


def create_token(payload: dict, expires_delta: timedelta) -> str:
    to_encode = payload.copy()

    expire = datetime.now(UTC) + expires_delta

    to_encode.update({"exp": expire})

    encoded_jwt = jwt.encode(
        to_encode, settings.TOKEN_SECRET_KEY, settings.TOKEN_ALGORITHM
    )

    return encoded_jwt


def create_access_token(
    payload: AccessTokenPayload,
    expire_minutes: int = settings.ACCESS_TOKEN_EXPIRE_MINUTES,
) -> str:
    to_encode = payload.model_dump()
    to_encode.update({"type": "access"})

    expire = timedelta(minutes=expire_minutes)

    return create_token(to_encode, expire)


def create_refresh_token(
    payload: RefreshTokenPayload, expire_days: int = settings.REFRESH_TOKEN_EXPIRE_DAYS
) -> str:
    to_encode = payload.model_dump()
    to_encode.update({"type": "refresh"})
    expire = timedelta(minutes=expire_days * 24 * 60)

    return create_token(to_encode, expire)


def decode_token(token) -> dict:

    payload = jwt.decode(
        token, settings.TOKEN_SECRET_KEY, algorithms=[settings.TOKEN_ALGORITHM]
    )

    return payload


def create_token_pair(user_data: UserSchema) -> TokenPair:
    access_token = create_access_token(
        AccessTokenPayload(
            sub=str(user_data.id),
            email=user_data.email,
            is_admin=user_data.is_admin,
        ),
        settings.ACCESS_TOKEN_EXPIRE_MINUTES,
    )

    refresh_token = create_refresh_token(
        RefreshTokenPayload(
            sub=str(user_data.id),
        ),
        settings.REFRESH_TOKEN_EXPIRE_DAYS,
    )

    return TokenPair(access=access_token, refresh=refresh_token)
