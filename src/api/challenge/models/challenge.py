from datetime import datetime

from sqlalchemy import Boolean, DateTime, Integer, String, Text
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from core.db import Base


class Challenge(Base):
    """Represents a challenge in privateer"""

    __tablename__ = "challenges"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255))
    description: Mapped[str] = mapped_column(Text, default="")
    visible: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime | None] = mapped_column(DateTime)
    tags: Mapped[list[str]] = mapped_column(ARRAY(String))
    flag: Mapped[str] = mapped_column(Text, default="")
    points: Mapped[int] = mapped_column(Integer)
    max_submissions: Mapped[int] = mapped_column(Integer, default=0)
    files = relationship(
        "ChallengeFile",
        back_populates="challenge",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
