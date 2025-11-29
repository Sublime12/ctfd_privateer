"""empty message

Revision ID: 0edbed289ddd
Revises: 166173728f72, b3c4d5e6f7a8
Create Date: 2025-11-15 02:00:52.731527

"""

from collections.abc import Sequence

# revision identifiers, used by Alembic.
revision: str = "0edbed289ddd"
down_revision: str | Sequence[str] | None = ("166173728f72", "b3c4d5e6f7a8")
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
