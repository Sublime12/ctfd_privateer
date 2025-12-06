"""merge heads

Revision ID: d8d0fbe352f3
Revises: 719bdbf9c90a, bca4f0b892a2
Create Date: 2025-12-06 00:27:54.588272

"""

from collections.abc import Sequence

# revision identifiers, used by Alembic.
revision: str = "d8d0fbe352f3"
down_revision: str | Sequence[str] | None = ("719bdbf9c90a", "bca4f0b892a2")
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
