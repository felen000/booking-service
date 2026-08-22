from typing import Annotated

from fastapi import APIRouter, Query, status

from app.dependencies import TokenDep
from app.routers.dependencies import RoomServiceDep
from app.schemas.rooms import (
    RoomCreateSchema,
    RoomFilterSchema,
    RoomInSchema,
    RoomSchema,
    RoomUpdateSchema,
)

router = APIRouter(prefix="/rooms", tags=["rooms"])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    responses={status.HTTP_401_UNAUTHORIZED: {"": ""}},
)
async def add_room(
    token: TokenDep, room_data: RoomInSchema, room_service: RoomServiceDep
) -> RoomSchema:
    user_id = int(token.sub)
    new_room = await room_service.add(
        room_data=RoomCreateSchema(owner_id=user_id, **room_data.model_dump())
    )
    return new_room


@router.get("")
async def get_all_rooms(
    room_service: RoomServiceDep, filter_data: Annotated[RoomFilterSchema, Query()]
) -> list[RoomSchema]:
    rooms = await room_service.get_all(filter_data)

    return rooms


@router.get(
    "/{room_id}",
    responses={
        status.HTTP_404_NOT_FOUND: {"": ""},
    },
)
async def get_by_id(room_id: int, room_service: RoomServiceDep) -> RoomSchema:
    room = await room_service.get_by_id(room_id)

    return room


@router.patch(
    "/{room_id}",
    responses={
        status.HTTP_401_UNAUTHORIZED: {"": ""},
        status.HTTP_403_FORBIDDEN: {"": ""},
        status.HTTP_404_NOT_FOUND: {"": ""},
    },
)
async def update_room(
    room_id: int,
    token: TokenDep,
    room_data: RoomUpdateSchema,
    room_service: RoomServiceDep,
) -> RoomSchema:
    user_id = int(token.sub)

    updated_room = await room_service.update(
        user_id=user_id, room_id=room_id, room_data=room_data
    )

    return updated_room


@router.delete(
    "/{room_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        status.HTTP_401_UNAUTHORIZED: {"": ""},
        status.HTTP_403_FORBIDDEN: {"": ""},
        status.HTTP_404_NOT_FOUND: {"": ""},
    },
)
async def delete_room(
    token: TokenDep, room_id: int, room_service: RoomServiceDep
) -> None:
    user_id = int(token.sub)
    await room_service.delete(user_id, room_id)
