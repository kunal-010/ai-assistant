import enum
import uuid

from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    String,
    Text,
    text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func

from src.database.base import Base


class JournalCategory(str, enum.Enum):
    DAILY_LOG = "daily log"
    FINANCE = "finance"
    IDEAS = "ideas"
    WORK = "work"
    OTHER = "other"


class JournalEntry(Base):
    __tablename__ = "journal_entry"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    content = Column(Text, nullable=False)
    content_hash = Column(String(64), nullable=True)
    last_embedded_hash = Column(String(64), nullable=True)
    needs_embedding = Column(Boolean, nullable=False, server_default=text("true"))
    embedding = Column(Vector(1536), nullable=True)
    category = Column(
        Enum(
            JournalCategory,
            name="journal_category",
            native_enum=True,
            values_callable=lambda values: [item.value for item in values],
            validate_strings=True,
        ),
        nullable=False,
    )
    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        index=True,
    )
    created_date = Column(
        Date,
        nullable=False,
        server_default=text("CURRENT_DATE"),
    )
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    __table_args__ = (
        Index("ix_journal_entry_user_created_at_id", "user_id", "created_at", "id"),
        Index(
            "uq_journal_entry_user_category_day",
            "user_id",
            "category",
            "created_date",
            unique=True,
        ),
    )
