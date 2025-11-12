from sqlalchemy import Boolean, DateTime, ForeignKeyConstraint, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from core.db import Base


class Submission(Base):
    __tablename__ = "submissions"
    __table_args__ = (
        ForeignKeyConstraint(
            ["user_id"],  # Column in THIS table
            ["users.id"],  # Target table and column (uses string name)
            ondelete="CASCADE",
        ),
        ForeignKeyConstraint(
            ["challenge_id"],  # Column in THIS table
            ["challenges.id"],  # Target table and column (uses string name)
            ondelete="CASCADE",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    challenge_id: Mapped[int] = mapped_column(nullable=False)
    user_id: Mapped[int] = mapped_column(nullable=False)
    flag: Mapped[str] = mapped_column(String, nullable=False)
    has_succeeded: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    submitted_at: Mapped[DateTime] = mapped_column(
        DateTime(
            timezone=True
        ),  # Note: Postgres timestamp without tz was used, this might be better
        nullable=False,
        server_default=func.now(),
    )
