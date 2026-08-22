from datetime import datetime

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel


class BookingModel(BaseModel):
    __tablename__ = "bookings"

    id: Mapped[int] = mapped_column(primary_key=True)
    check_in_time: Mapped[datetime]
    check_out_time: Mapped[datetime]
    guests_count: Mapped[int]
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id", ondelete="CASCADE"))
    guest: Mapped["UserModel"] = relationship(lazy="selectin")  # type: ignore
    room: Mapped["RoomModel"] = relationship(lazy="selectin")  # type: ignore
