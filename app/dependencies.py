from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt.exceptions import DecodeError

from app.schemas.tokens import AccessTokenPayload
from app.services.token import decode_token

security = HTTPBearer()


def verify_token(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)],
) -> AccessTokenPayload:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials.scheme != "Bearer":
        raise credentials_exception

    try:
        payload = decode_token(credentials.credentials)
    except DecodeError:
        raise credentials_exception

    if payload.get("type") != "access":
        raise credentials_exception

    return AccessTokenPayload(**payload)


def verify_admin(token: Annotated[AccessTokenPayload, Depends(verify_token)]) -> None:
    if not token.is_admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not allowed")


TokenDep = Annotated[AccessTokenPayload, Depends(verify_token)]
