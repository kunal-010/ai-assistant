import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from src.models.journal_entries import JournalCategory


class JournalEntryCreate(BaseModel):
    id: uuid.UUID | None = None
    content: str
    category: JournalCategory


class JournalEntryResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    content: str
    category: JournalCategory
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class JournalEntryListResponse(BaseModel):
    items: list[JournalEntryResponse]
    next_cursor: str | None = None
