"""merge heads

Revision ID: 5b27c570887c
Revises: 465e13e3f45e, b3c4d5e6f7a8
Create Date: 2025-11-18 17:03:33.587008

"""

from collections.abc import Sequence

# revision identifiers, used by Alembic.
revision: str = "5b27c570887c"
down_revision: str | Sequence[str] | None = ("465e13e3f45e", "b3c4d5e6f7a8")
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
