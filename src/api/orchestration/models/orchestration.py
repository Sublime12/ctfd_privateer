from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import JSON, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.db import Base

if TYPE_CHECKING:
    from .build import Build


class Orchestration(Base):
    __tablename__ = "orchestrations"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    challenge_id: Mapped[int] = mapped_column(ForeignKey("challenges.id"))
    kind: Mapped[str] = mapped_column(String(32), default="dockerfile")
    internal_port: Mapped[int] = mapped_column()
    bundle_path: Mapped[str] = mapped_column(Text)
    spec: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    active_build_id: Mapped[int | None] = mapped_column(
        ForeignKey(
            "builds.id",
            name="fk_orchestrations_active_build_id",
        ),
        nullable=True,
    )
    created_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(default=func.now())
    updated_at: Mapped[datetime] = mapped_column(default=func.now())

    active_build: Mapped["Build | None"] = relationship(
        foreign_keys=[active_build_id],
        post_update=True,
    )
    builds: Mapped[list["Build"]] = relationship(
        back_populates="orchestration",
        foreign_keys="Build.orchestration_id",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
