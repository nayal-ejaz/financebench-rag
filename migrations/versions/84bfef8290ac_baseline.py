"""baseline

Revision ID: 84bfef8290ac
Revises: 
Create Date: 2026-12-13 00:03:39.009239

"""
from collections.abc import Sequence

# revision identifiers, used by Alembic.
revision: str = '84bfef8290ac'
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""


def downgrade() -> None:
    """Downgrade schema."""
