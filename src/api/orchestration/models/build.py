from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.db import Base

if TYPE_CHECKING:
    from .instance import Instance
    from .orchestration import Orchestration


class Build(Base):
    __tablename__ = "builds"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    orchestration_id: Mapped[int] = mapped_column(
        ForeignKey(
            "orchestrations.id",
            ondelete="CASCADE",
            name="fk_builds_orchestration_id",
        )
    )

    status: Mapped[str] = mapped_column(String(32), default="pending")
    image_tag: Mapped[str | None] = mapped_column(String(255), nullable=True)
    logs: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    finished_at: Mapped[datetime | None] = mapped_column(nullable=True)

    orchestration: Mapped["Orchestration"] = relationship(
        back_populates="builds",
        foreign_keys=[orchestration_id],
    )
    instances: Mapped[list["Instance"]] = relationship(
        back_populates="build",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
