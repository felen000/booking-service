from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel


class UserModel(BaseModel):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True)
    email: Mapped[str] = mapped_column(String(50), unique=True)
    hashed_password: Mapped[str] = mapped_column(nullable=False)
    is_admin: Mapped[bool] = mapped_column(default=False)

    booked_rooms: Mapped[list["RoomModel"]] = relationship(  # type: ignore
        back_populates="guests", secondary="bookings", viewonly=True
    )
    owned_rooms: Mapped[list["RoomModel"]] = relationship(back_populates="owner")  # type: ignore
