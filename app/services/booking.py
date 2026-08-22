from app.cache.redis import RedisCacheDep
from app.config import settings
from app.database import SessionDep
from app.exceptions.rooms import (
    BookingNotFoundError,
    InvalidDateError,
    InvalidGuestsCountError,
    RoomAlreadyBookedError,
    RoomNotFoundError,
)
from app.exceptions.users import NotAllowedError
from app.schemas.bookings import BookingCreateSchema, BookingSchema, TicketSchema
from app.services.dependencies import BookingRepoDep, RoomRepoDep
from app.tasks.tasks import notification_task


class BookingService:
    def __init__(
        self,
        session: SessionDep,
        booking_repo: BookingRepoDep,
        room_repo: RoomRepoDep,
        cache: RedisCacheDep,
    ) -> None:
        self.booking_repo = booking_repo
        self.room_repo = room_repo
        self.session = session
        self.cache = cache

    async def create(self, booking_data: BookingCreateSchema) -> BookingSchema:
        if booking_data.check_out_time <= booking_data.check_in_time:
            raise InvalidDateError()

        room = await self.room_repo.get_by_id_for_update(booking_data.room_id)

        if not room:
            raise RoomNotFoundError()

        if booking_data.guests_count > room.seats_count:
            raise InvalidGuestsCountError()

        is_available = await self.booking_repo.is_room_available(
            booking_data.room_id,
            booking_data.check_in_time,
            booking_data.check_out_time,
        )

        if not is_available:
            raise RoomAlreadyBookedError()

        booking = await self.booking_repo.create(booking_data)
        result = BookingSchema.model_validate(booking)

        ticket = TicketSchema(
            usermail=booking.guest.email,
            room_name=booking.room.name,
            **booking_data.model_dump(),
        )
        await self.session.commit()
        await self.cache.clear_search_cache(settings.CACHE_ROOMS_PREFIX)

        notification_task.delay(ticket.model_dump())

        return result

    async def delete(self, user_id: int, booking_id: int) -> bool:
        await self.cache.clear_search_cache(settings.CACHE_ROOMS_PREFIX)

        booking = await self.booking_repo.get_by_id(booking_id)

        if not booking:
            raise BookingNotFoundError()

        if booking.user_id != user_id:
            raise NotAllowedError()

        deleted = await self.booking_repo.delete(booking_id)
        await self.session.commit()
        return deleted
