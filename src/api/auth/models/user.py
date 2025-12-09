from sqlalchemy import Boolean, DateTime, Integer, String, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column

from core.db import Base


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    administrator: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")
    affiliation: Mapped[str] = mapped_column(String(255), default="")
    team: Mapped[str] = mapped_column(String(50), index=True, nullable=True)
    team_captain: Mapped[bool] = mapped_column(Boolean, server_default="0")
    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    @classmethod
    async def get_user_by_username(cls, db: AsyncSession, username: str) -> "User | None":
        stmt = select(cls).where(cls.username == username)
        res = await db.execute(stmt)
        return res.scalar_one_or_none()
