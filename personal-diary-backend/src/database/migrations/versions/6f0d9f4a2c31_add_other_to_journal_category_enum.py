"""Add other to journal_category enum

Revision ID: 6f0d9f4a2c31
Revises: d1b4d772b950
Create Date: 2026-04-06 12:30:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "6f0d9f4a2c31"
down_revision: str | Sequence[str] | None = "d1b4d772b950"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute(
        sa.text(
            """
            ALTER TYPE journal_category
            ADD VALUE IF NOT EXISTS 'other'
            """
        )
    )


def downgrade() -> None:
    """Downgrade schema."""
    # PostgreSQL does not support removing enum values in place.
    # Leaving this as a no-op keeps downgrade safe and explicit.
    pass
