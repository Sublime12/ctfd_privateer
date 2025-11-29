"""change tables to cascade on delete

Revision ID: bca4f0b892a2
Revises: f39ef0646170
Create Date: 2025-11-28 23:39:17.419622
"""

from collections.abc import Sequence

from alembic import op

revision: str = "bca4f0b892a2"
down_revision: str | Sequence[str] | None = "f39ef0646170"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.drop_constraint("instances_build_id_fkey", "instances", type_="foreignkey")
    op.create_foreign_key(
        "instances_build_id_fkey",
        "instances",
        "builds",
        ["build_id"],
        ["id"],
        ondelete="CASCADE",
    )

    op.drop_constraint("builds_orchestration_id_fkey", "builds", type_="foreignkey")
    op.create_foreign_key(
        "fk_builds_orchestration_id",
        "builds",
        "orchestrations",
        ["orchestration_id"],
        ["id"],
        ondelete="CASCADE",
    )

    op.drop_constraint("orchestrations_active_build_id_fkey", "orchestrations", type_="foreignkey")
    op.create_foreign_key(
        "fk_orchestrations_active_build_id",
        "orchestrations",
        "builds",
        ["active_build_id"],
        ["id"],
        ondelete="SET NULL",
    )
