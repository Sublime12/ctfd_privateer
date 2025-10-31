from datetime import datetime

from sqlalchemy import Boolean, DateTime, Integer, String
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.sql import func

EMPTY_CHALL_NAME = "YOU SHOULD NAME ME"


class Base(DeclarativeBase):
    """Base model class for alembic"""

    pass


class Challenge(Base):
    """Represents a challenge in privateer"""

    __tablename__ = "challenges"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), default=EMPTY_CHALL_NAME)
    description: Mapped[str] = mapped_column(String(2000), default="")
    visible: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime | None] = mapped_column(DateTime)
    tags: Mapped[list[str]] = mapped_column(ARRAY(String))
    flag: Mapped[str] = mapped_column(String(2000), default="")
    points: Mapped[int] = mapped_column(Integer)
