from collections.abc import Sequence

from sqlalchemy import DateTime, Integer, Row, String, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column

from core.db import Base


class Setting(Base):
    __tablename__ = "settings"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    key: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    value: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    @classmethod
    async def get_all_as_dict(cls, db: AsyncSession) -> Sequence[Row[tuple[str, str]]]:
        stmt = select(cls.key, cls.value)
        res = await db.execute(stmt)
        return res.all()

    @classmethod
    async def get_setting_by_key(cls, db: AsyncSession, key: str) -> "Setting | None":
        stmt = select(cls).where(cls.key == key)
        res = await db.execute(stmt)
        return res.scalar_one_or_none()
