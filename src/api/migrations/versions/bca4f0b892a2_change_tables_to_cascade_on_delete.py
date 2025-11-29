"""change tables to cascade on delete

Revision ID: bca4f0b892a2
Revises: f39ef0646170
Create Date: 2025-11-28 23:39:17.419622
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "bca4f0b892a2"
down_revision: str | Sequence[str] | None = "f39ef0646170"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # instances.build_id → builds.id  (add ON DELETE CASCADE)
    op.drop_constraint("instances_build_id_fkey", "instances", type_="foreignkey")
    op.create_foreign_key(
        "instances_build_id_fkey",
        "instances",
        "builds",
        ["build_id"],
        ["id"],
        ondelete="CASCADE",
    )

    # builds.orchestration_id → orchestrations.id  (ensure ON DELETE CASCADE)
    op.drop_constraint("builds_orchestration_id_fkey", "builds", type_="foreignkey")
    op.create_foreign_key(
        "builds_orchestration_id_fkey",
        "builds",
        "orchestrations",
        ["orchestration_id"],
        ["id"],
        ondelete="CASCADE",
    )

    # orchestrations.active_build_id → builds.id  (SET NULL when build is deleted)
    op.drop_constraint(
        "orchestrations_active_build_id_fkey", "orchestrations", type_="foreignkey"
    )
    op.create_foreign_key(
        "orchestrations_active_build_id_fkey",
        "orchestrations",
        "builds",
        ["active_build_id"],
        ["id"],
        ondelete="SET NULL",
    )


def downgrade() -> None:
    # roll back to no ON DELETE behavior (or whatever was there before)

    op.drop_constraint("instances_build_id_fkey", "instances", type_="foreignkey")
    op.create_foreign_key(
        "instances_build_id_fkey",
        "instances",
        "builds",
        ["build_id"],
        ["id"],
    )

    op.drop_constraint("builds_orchestration_id_fkey", "builds", type_="foreignkey")
    op.create_foreign_key(
        "builds_orchestration_id_fkey",
        "builds",
        "orchestrations",
        ["orchestration_id"],
        ["id"],
    )

    op.drop_constraint(
        "orchestrations_active_build_id_fkey", "orchestrations", type_="foreignkey"
    )
    op.create_foreign_key(
        "orchestrations_active_build_id_fkey",
        "orchestrations",
        "builds",
        ["active_build_id"],
        ["id"],
    )
