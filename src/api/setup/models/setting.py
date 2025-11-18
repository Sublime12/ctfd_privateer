from sqlalchemy import DateTime, Integer, String, Text, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column

from core.db import Base


class Setting(Base):
    __tablename__ = "settings"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    key: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    value: Mapped[str] = mapped_column(Text, nullable=False)
    slogan: Mapped[str | None] = mapped_column(String(255), nullable=True)

    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    @classmethod
    async def get_all_as_dict(cls, db: AsyncSession) -> dict[str, str]:
        stmt = select(cls.key, cls.value)
        res = await db.execute(stmt)
        maps = res.mappings().all()
        return {m["key"]: m["value"] for m in maps}

    @classmethod
    async def get_setting_by_key(cls, db: AsyncSession, key: str) -> "Setting | None":
        stmt = select(cls).where(cls.key == key)
        res = await db.execute(stmt)
        return res.scalar_one_or_none()
