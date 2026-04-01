"""seed initial user

Revision ID: b7c5d2f4a9e1
Revises: 4d3bff476b8a
Create Date: 2026-02-18 02:20:00.000000

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "b7c5d2f4a9e1"
down_revision: Union[str, Sequence[str], None] = "4d3bff476b8a"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


SEED_USER_EMAIL = "owner@personaldiary.local"
SEED_USER_NAME = "Diary Owner"
SEED_USER_ID = "f3a0893f-94e2-4616-a0cc-f5f9158135f2"
SEED_USER_HASH = (
    "$argon2id$v=19$m=65536,t=3,p=4$nFPKmXPu3du71zqH0Pqf8w$"
    "GYkxCTB+Md+2Mqyfi3S5m0GyHZWU9z2z4lxmnX/qxxw"
)


def upgrade() -> None:
    """Upgrade schema."""
    conn = op.get_bind()
    existing = conn.execute(
        sa.text("SELECT id FROM users WHERE email = :email"),
        {"email": SEED_USER_EMAIL},
    ).first()
    if existing is not None:
        return

    conn.execute(
        sa.text(
            """
            INSERT INTO users (id, name, email, hashed_password)
            VALUES (:id, :name, :email, :hashed_password)
            """
        ),
        {
            "id": SEED_USER_ID,
            "name": SEED_USER_NAME,
            "email": SEED_USER_EMAIL,
            "hashed_password": SEED_USER_HASH,
        },
    )


def downgrade() -> None:
    """Downgrade schema."""
    conn = op.get_bind()
    conn.execute(
        sa.text("DELETE FROM users WHERE email = :email"),
        {"email": SEED_USER_EMAIL},
    )
