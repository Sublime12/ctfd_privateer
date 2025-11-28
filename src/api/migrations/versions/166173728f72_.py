"""empty message

Revision ID: 166173728f72
Revises: 719bdbf9c90a, efd525ab8b23
Create Date: 2025-11-14 14:19:58.344392

"""

from collections.abc import Sequence

# revision identifiers, used by Alembic.
revision: str = "166173728f72"
down_revision: str | Sequence[str] | None = ("719bdbf9c90a", "efd525ab8b23")
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
