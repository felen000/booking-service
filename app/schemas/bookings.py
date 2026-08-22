from datetime import UTC, datetime

from pydantic import BaseModel, ConfigDict, PositiveInt, field_validator


class BookingInSchema(BaseModel):
    room_id: PositiveInt
    guests_count: PositiveInt
    check_in_time: datetime
    check_out_time: datetime

    @field_validator("check_in_time", "check_out_time")
    @classmethod
    def convert_to_utc(cls, v: datetime) -> datetime:
        if v.tzinfo is None:
            return v.replace(tzinfo=UTC)
        return v.astimezone(UTC)


class BookingCreateSchema(BookingInSchema):
    user_id: int


class BookingSchema(BookingCreateSchema):
    id: int

    model_config = ConfigDict(from_attributes=True)


class TicketSchema(BookingCreateSchema):
    usermail: str
    room_name: str
