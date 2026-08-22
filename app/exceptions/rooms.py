from fastapi import status

from app.exceptions.base import AlreadyExistError, InvalidInputError, NotFoundError


class RoomNotFoundError(NotFoundError):
    def __init__(self, message: str = "Room not found."):
        super().__init__(message)


class BookingNotFoundError(NotFoundError):
    def __init__(self, message: str = "Booking not found."):
        super().__init__(message)


class RoomAlreadyBookedError(AlreadyExistError):
    def __init__(self, message: str = "Room already booked."):
        super().__init__(message)


class InvalidDateError(InvalidInputError):
    def __init__(
        self,
        message: str = "Invalid date.",
        status=status.HTTP_422_UNPROCESSABLE_CONTENT,
    ):
        super().__init__(message, status)


class InvalidGuestsCountError(InvalidInputError):
    def __init__(
        self,
        message: str = "Invalid guests count.",
        status=status.HTTP_422_UNPROCESSABLE_CONTENT,
    ):
        super().__init__(message, status)
