from fastapi import APIRouter, status

from app.dependencies import TokenDep
from app.routers.dependencies import BookingServiceDep
from app.schemas.bookings import BookingCreateSchema, BookingInSchema, BookingSchema

router = APIRouter(prefix="/bookings", tags=["booking"])


@router.post(
    "",
    responses={
        status.HTTP_401_UNAUTHORIZED: {"": ""},
    },
)
async def book_room(
    payload: BookingInSchema, token: TokenDep, booking_service: BookingServiceDep
) -> BookingSchema:
    booking_data = BookingCreateSchema(user_id=int(token.sub), **payload.model_dump())
    booking = await booking_service.create(booking_data)

    return booking


@router.delete(
    "/{booking_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        status.HTTP_401_UNAUTHORIZED: {"": ""},
        status.HTTP_403_FORBIDDEN: {"": ""},
    },
)
async def cancel_booking(
    booking_id: int, token: TokenDep, booking_service: BookingServiceDep
) -> None:
    user_id = int(token.sub)

    await booking_service.delete(user_id, booking_id)
