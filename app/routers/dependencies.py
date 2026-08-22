from typing import Annotated

from fastapi import Depends

from app.cache.redis import RedisCacheDep
from app.database import SessionDep
from app.services import AuthService, BookingService, RoomService
from app.services.dependencies import (
    BookingRepoDep,
    RoomRepoDep,
    TokenRepoDep,
    UserRepoDep,
)


def get_auth_service(
    session: SessionDep, token_repo: TokenRepoDep, user_repo: UserRepoDep
) -> AuthService:
    return AuthService(session=session, token_repo=token_repo, user_repo=user_repo)


def get_room_service(
    session: SessionDep,
    room_repo: RoomRepoDep,
    user_repo: UserRepoDep,
    cache: RedisCacheDep,
) -> RoomService:
    return RoomService(
        session=session, room_repo=room_repo, user_repo=user_repo, cache=cache
    )


def get_booking_service(
    session: SessionDep,
    room_repo: RoomRepoDep,
    booking_repo: BookingRepoDep,
    cache: RedisCacheDep,
) -> BookingService:
    return BookingService(
        session=session, room_repo=room_repo, booking_repo=booking_repo, cache=cache
    )


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]
RoomServiceDep = Annotated[RoomService, Depends(get_room_service)]
BookingServiceDep = Annotated[BookingService, Depends(get_booking_service)]
