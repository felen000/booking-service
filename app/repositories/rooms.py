from sqlalchemy import (
    and_,
    delete,
    exists,
    not_,
    or_,
    select,
)
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import BookingModel, RoomModel
from app.schemas.rooms import RoomCreateSchema, RoomFilterSchema, RoomUpdateSchema


class RoomRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, room_data: RoomCreateSchema) -> RoomModel:
        new_room = RoomModel(**room_data.model_dump())
        self.session.add(new_room)
        await self.session.flush()
        await self.session.refresh(new_room)

        return new_room

    async def get_by_id(self, room_id: int) -> RoomModel | None:
        return await self.session.get(RoomModel, room_id)

    async def get_by_id_for_update(self, room_id: int) -> RoomModel | None:
        stmt = select(RoomModel).where(RoomModel.id == room_id).with_for_update()

        result = await self.session.execute(stmt)

        return result.scalar_one_or_none()

    async def get_all(self, filter: RoomFilterSchema) -> list[RoomModel]:
        stmt = select(RoomModel)

        if filter.check_in_time:
            stmt = stmt.where(
                not_(
                    exists(
                        select(BookingModel).where(
                            and_(
                                RoomModel.id == BookingModel.room_id,
                                not_(
                                    or_(
                                        BookingModel.check_in_time
                                        >= filter.check_out_time,
                                        BookingModel.check_out_time
                                        <= filter.check_in_time,
                                    )
                                ),
                            )
                        )
                    )
                )
            )

        if filter.seats_count:
            stmt = stmt.where(RoomModel.seats_count >= filter.seats_count)

        stmt = stmt.offset(filter.offset).limit(filter.limit)
        res = await self.session.execute(stmt)
        rows = res.scalars().all()

        return list(rows)

    async def update(self, room: RoomModel, room_data: RoomUpdateSchema) -> RoomModel:
        for attr, value in room_data.model_dump(exclude_unset=True).items():
            setattr(room, attr, value)

        await self.session.flush()

        return room

    async def delete(self, room_id: int) -> bool:
        stmt = delete(RoomModel).where(RoomModel.id == room_id).returning(RoomModel.id)
        res = await self.session.execute(stmt)
        deleted_id = res.scalar_one_or_none()

        return deleted_id is not None
