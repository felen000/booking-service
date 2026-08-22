from typing import Annotated

from fastapi import APIRouter, Cookie, Response, status

from app.config import settings
from app.routers.dependencies import AuthServiceDep
from app.schemas.tokens import AccessToken
from app.schemas.users import UserInSchema

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/signup",
    responses={status.HTTP_409_CONFLICT: {"description": "Username Already In Use"}},
)
async def signup(
    user_in: UserInSchema, auth_service: AuthServiceDep, response: Response
) -> AccessToken:
    token_pair = await auth_service.signup(user_in)

    response.set_cookie(
        key="refresh_token",
        value=token_pair.refresh,
        httponly=True,
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
    )

    return AccessToken(access_token=token_pair.access, token_type="bearer")


@router.post(
    "/login",
    responses={status.HTTP_401_UNAUTHORIZED: {"description": "Invalid Credentials"}},
)
async def login(
    user_in: UserInSchema, auth_service: AuthServiceDep, response: Response
) -> AccessToken:
    token_pair = await auth_service.login(user_in)

    response.set_cookie(
        key="refresh_token",
        value=token_pair.refresh,
        httponly=True,
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
    )

    return AccessToken(access_token=token_pair.access, token_type="bearer")


@router.post(
    "/refresh",
    responses={status.HTTP_401_UNAUTHORIZED: {"description": "Invalid Credentials"}},
)
async def refresh(
    refresh_token: Annotated[str, Cookie()],
    auth_service: AuthServiceDep,
    response: Response,
) -> AccessToken:
    token_pair = await auth_service.refresh(refresh_token)
    response.set_cookie(
        key="refresh_token",
        value=token_pair.refresh,
        httponly=True,
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
    )
    return AccessToken(access_token=token_pair.access, token_type="bearer")


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    auth_service: AuthServiceDep,
    response: Response,
    refresh_token: Annotated[str | None, Cookie()] = None,
) -> None:
    if not refresh_token:
        return
    await auth_service.logout(refresh_token)
    response.delete_cookie("refresh_token")
