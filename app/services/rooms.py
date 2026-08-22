from datetime import timedelta

from app.cache.redis import RedisCacheDep
from app.cache.utils import build_filter_cache_key
from app.config import settings
from app.database import SessionDep
from app.exceptions.rooms import RoomNotFoundError
from app.exceptions.users import NotAllowedError, UserNotFoundError
from app.schemas.rooms import (
    RoomCreateSchema,
    RoomFilterSchema,
    RoomSchema,
    RoomUpdateSchema,
)
from app.services.dependencies import RoomRepoDep, UserRepoDep


class RoomService:
    def __init__(
        self,
        session: SessionDep,
        room_repo: RoomRepoDep,
        user_repo: UserRepoDep,
        cache: RedisCacheDep,
    ) -> None:
        self.session = session
        self.room_repo = room_repo
        self.user_repo = user_repo
        self.cache = cache

    async def add(self, room_data: RoomCreateSchema) -> RoomSchema:
        await self.cache.clear_search_cache(f"{settings.CACHE_ROOMS_PREFIX}")

        owner = await self.user_repo.get_by_id(room_data.owner_id)

        if owner is None:
            raise UserNotFoundError()

        room = await self.room_repo.create(room_data)
        result = RoomSchema.model_validate(room)
        await self.session.commit()

        return result

    async def update(
        self, user_id: int, room_id: int, room_data: RoomUpdateSchema
    ) -> RoomSchema:
        await self.cache.clear_search_cache(f"{settings.CACHE_ROOMS_PREFIX}")
        await self.cache.delete(f"{settings.CACHE_ROOMS_PREFIX}:{room_id}")

        owner = await self.user_repo.get_by_id(user_id)

        if owner is None:
            raise UserNotFoundError()

        room = await self.room_repo.get_by_id(room_id=room_id)

        if not room:
            raise RoomNotFoundError()

        if user_id != room.owner_id:
            raise NotAllowedError()

        updated_room = await self.room_repo.update(room, room_data)
        result = RoomSchema.model_validate(updated_room, from_attributes=True)
        await self.session.commit()

        return result

    async def get_by_id(self, room_id: int) -> RoomSchema:
        room_from_cache = await self.cache.get(
            f"{settings.CACHE_ROOMS_PREFIX}:{room_id}"
        )
        if room_from_cache:
            return RoomSchema.model_validate(room_from_cache)

        room_from_db = await self.room_repo.get_by_id(room_id)

        if not room_from_db:
            raise RoomNotFoundError()
        room = RoomSchema.model_validate(room_from_db)

        await self.cache.set(
            f"{settings.CACHE_ROOMS_PREFIX}:{room_id}", room.model_dump()
        )

        return room

    async def get_all(self, filter_data: RoomFilterSchema) -> list[RoomSchema]:
        if filter_data.check_in_time and not filter_data.check_out_time:
            filter_data.check_out_time = filter_data.check_in_time + timedelta(days=1)

        cache_key = build_filter_cache_key(
            f"{settings.CACHE_ROOMS_PREFIX}:search", filter_data.model_dump()
        )

        rooms_from_cache = await self.cache.get(cache_key)
        if rooms_from_cache:
            return [RoomSchema(**room) for room in rooms_from_cache]

        rows = await self.room_repo.get_all(filter_data)
        rooms: list[RoomSchema] = []
        for row in rows:
            rooms.append(
                RoomSchema(
                    id=row.id,
                    name=row.name,
                    description=row.description,
                    seats_count=row.seats_count,
                    owner_id=row.owner_id,
                )
            )
        rooms_for_cache = [room.model_dump() for room in rooms]
        await self.cache.set(cache_key, rooms_for_cache)
        return rooms

    async def delete(self, user_id: int, room_id: int) -> None:
        await self.cache.clear_search_cache(f"{settings.CACHE_ROOMS_PREFIX}")
        await self.cache.delete(f"{settings.CACHE_ROOMS_PREFIX}:{room_id}")
        owner = await self.user_repo.get_by_id(user_id)
        if owner is None:
            raise UserNotFoundError()

        room = await self.room_repo.get_by_id(room_id=room_id)

        if not room:
            raise RoomNotFoundError()

        if user_id != room.owner_id:
            raise NotAllowedError()

        await self.room_repo.delete(room_id)
        await self.session.commit()
