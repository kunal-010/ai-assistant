"""add journal entry table

Revision ID: c2e4f8a1d9b7
Revises: b7c5d2f4a9e1
Create Date: 2026-02-19 23:10:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "c2e4f8a1d9b7"
down_revision: str | Sequence[str] | None = "b7c5d2f4a9e1"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

journal_category = postgresql.ENUM(
    "daily log",
    "finance",
    "ideas",
    "work",
    name="journal_category",
    create_type=False,
)


def upgrade() -> None:
    """Upgrade schema."""
    bind = op.get_bind()
    journal_category.create(bind, checkfirst=True)

    op.create_table(
        "journal_entry",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("category", journal_category, nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "created_date",
            sa.Date(),
            server_default=sa.text("CURRENT_DATE"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_journal_entry_user_id", "journal_entry", ["user_id"], unique=False
    )
    op.create_index(
        "ix_journal_entry_created_at", "journal_entry", ["created_at"], unique=False
    )
    op.create_index(
        "ix_journal_entry_user_created_at_id",
        "journal_entry",
        ["user_id", "created_at", "id"],
        unique=False,
    )
    op.create_index(
        "uq_journal_entry_user_category_day",
        "journal_entry",
        ["user_id", "category", "created_date"],
        unique=True,
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index("uq_journal_entry_user_category_day", table_name="journal_entry")
    op.drop_index("ix_journal_entry_user_created_at_id", table_name="journal_entry")
    op.drop_index("ix_journal_entry_created_at", table_name="journal_entry")
    op.drop_index("ix_journal_entry_user_id", table_name="journal_entry")
    op.drop_table("journal_entry")

    bind = op.get_bind()
    journal_category.drop(bind, checkfirst=True)
