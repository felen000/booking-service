from datetime import datetime

from sqlalchemy import delete, not_, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import BookingModel
from app.schemas.bookings import BookingCreateSchema


class BookingRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, booking_info: BookingCreateSchema) -> BookingModel:
        booking = BookingModel(**booking_info.model_dump())
        self.session.add(booking)
        await self.session.flush()
        await self.session.refresh(booking)

        return booking

    async def get_by_id(self, booking_id: int) -> BookingModel | None:
        return await self.session.get(BookingModel, booking_id)

    async def get_all_by_room(self, room_id: int) -> list[BookingModel]:
        stmt = select(BookingModel).where(BookingModel.room_id == room_id)
        res = await self.session.execute(stmt)
        bookings = list(res.scalars().all())

        return bookings

    async def get_all_by_user(self, user_id: int) -> list[BookingModel]:
        stmt = select(BookingModel).where(BookingModel.user_id == user_id)
        res = await self.session.execute(stmt)
        bookings = list(res.scalars().all())

        return bookings

    async def is_room_available(
        self, room_id: int, check_in_time: datetime, check_out_time: datetime
    ) -> bool:
        stmt = (
            select(BookingModel)
            .where(BookingModel.room_id == room_id)
            .where(
                not_(
                    or_(
                        BookingModel.check_in_time >= check_out_time,
                        BookingModel.check_out_time <= check_in_time,
                    )
                )
            )
        )

        result = await self.session.execute(stmt)
        bookings = result.scalars().all()

        return len(bookings) == 0

    async def delete(self, booking_id: int) -> bool:
        stmt = (
            delete(BookingModel)
            .where(BookingModel.id == booking_id)
            .returning(BookingModel.id)
        )
        res = await self.session.execute(stmt)
        deleted_id = res.scalar_one_or_none()

        return deleted_id is not None
