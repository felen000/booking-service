from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseModel


class TokenModel(BaseModel):
    __tablename__ = "tokens"

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
        nullable=False,
        unique=True,
    )
    hashed_token: Mapped[str] = mapped_column(nullable=False)
