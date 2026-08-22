from typing import Annotated

from fastapi import Depends

from app.database import SessionDep
from app.repositories import (
    BookingRepository,
    RoomRepository,
    TokenRepository,
    UserRepository,
)


def get_user_repository(session: SessionDep) -> UserRepository:
    return UserRepository(session)


def get_token_repository(session: SessionDep) -> TokenRepository:
    return TokenRepository(session)


def get_room_repository(session: SessionDep) -> RoomRepository:
    return RoomRepository(session)


def get_booking_repository(session: SessionDep) -> BookingRepository:
    return BookingRepository(session)


UserRepoDep = Annotated[UserRepository, Depends(get_user_repository)]
TokenRepoDep = Annotated[TokenRepository, Depends(get_token_repository)]
RoomRepoDep = Annotated[RoomRepository, Depends(get_room_repository)]
BookingRepoDep = Annotated[BookingRepository, Depends(get_booking_repository)]
