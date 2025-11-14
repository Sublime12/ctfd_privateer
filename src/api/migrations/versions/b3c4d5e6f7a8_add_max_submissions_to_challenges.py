"""add max_submissions to challenges

Revision ID: b3c4d5e6f7a8
Revises: efd525ab8b23
Create Date: 2025-11-14 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "b3c4d5e6f7a8"
down_revision = "efd525ab8b23"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "challenges",
        sa.Column("max_submissions", sa.Integer(), nullable=False, server_default="0"),
    )


def downgrade() -> None:
    op.drop_column("challenges", "max_submissions")
