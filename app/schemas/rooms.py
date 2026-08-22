from datetime import UTC, datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    NonNegativeInt,
    PositiveInt,
    field_validator,
)


class RoomInSchema(BaseModel):
    name: str
    description: str
    seats_count: PositiveInt


class RoomUpdateSchema(BaseModel):
    name: str | None = None
    description: str | None = None
    seats_count: PositiveInt | None = None


class RoomCreateSchema(RoomInSchema):
    owner_id: int


class RoomSchema(RoomCreateSchema):
    id: int

    model_config = ConfigDict(from_attributes=True)


class RoomFilterSchema(BaseModel):
    seats_count: PositiveInt | None = None
    check_in_time: datetime | None = None
    check_out_time: datetime | None = None
    offset: NonNegativeInt = 0
    limit: PositiveInt = Field(default=10, le=100)

    @field_validator("check_in_time", "check_out_time")
    @classmethod
    def convert_to_utc(cls, v: datetime) -> datetime:
        if v.tzinfo is None:
            return v.replace(tzinfo=UTC)
        return v.astimezone(UTC)
