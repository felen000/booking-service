from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel


class RoomModel(BaseModel):
    __tablename__ = "rooms"

    id: Mapped[int] = mapped_column(primary_key=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    name: Mapped[str]
    description: Mapped[str] = mapped_column(nullable=True)
    seats_count: Mapped[int]

    owner: Mapped["UserModel"] = relationship(  # type: ignore
        back_populates="owned_rooms", viewonly=True
    )
    guests: Mapped[list["UserModel"]] = relationship(  # type: ignore
        back_populates="booked_rooms", secondary="bookings", viewonly=True
    )  # type: ignore
    bookings: Mapped[list["BookingModel"]] = relationship(viewonly=True)  # type: ignore
