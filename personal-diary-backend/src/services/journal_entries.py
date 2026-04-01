import base64
import json
import uuid
from datetime import UTC, date, datetime

from sqlalchemy import Date, and_, cast, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.exceptions import NotFoundException, ValidationException
from src.models.journal_entries import JournalCategory, JournalEntry
from src.schemas.journal_entries import JournalEntryCreate

class JournalEntryService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def upsert_entry(
        self,
        user_id: uuid.UUID,
        entry_in: JournalEntryCreate,
    ) -> JournalEntry:
        existing_entry = None
        if entry_in.id:
            result = await self.db.execute(
                select(JournalEntry).where(
                    JournalEntry.id == entry_in.id,
                    JournalEntry.user_id == user_id,
                )
            )
            existing_entry = result.scalars().first()
            if not existing_entry:
                raise NotFoundException(message="Journal entry not found")

        if existing_entry:
            current_utc_date = datetime.now(UTC).date()
            if existing_entry.created_at.date() != current_utc_date:
                raise ValidationException(
                    message="Journal entries can only be updated on the same day"
                )
            existing_entry.content = entry_in.content
            existing_entry.category = entry_in.category
            existing_entry.updated_at = datetime.now(UTC)
            self.db.add(existing_entry)
            entry = existing_entry
        else:
            entry = JournalEntry(
                user_id=user_id,
                content=entry_in.content,
                category=entry_in.category,
            )
            self.db.add(entry)

        try:
            await self.db.commit()
        except IntegrityError:
            await self.db.rollback()
            raise ValidationException(
                message="Only one journal entry per day per category is allowed"
            ) from None

        await self.db.refresh(entry)
        return entry

    async def get_entry(
        self,
        entry_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> JournalEntry | None:
        result = await self.db.execute(
            select(JournalEntry).where(
                JournalEntry.id == entry_id,
                JournalEntry.user_id == user_id,
            )
        )
        return result.scalars().first()

    async def list_entries(
        self,
        user_id: uuid.UUID,
        limit: int = 20,
        cursor: str | None = None,
        category: JournalCategory | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> tuple[list[JournalEntry], str | None]:
        stmt = select(JournalEntry).where(JournalEntry.user_id == user_id)

        if category is not None:
            stmt = stmt.where(JournalEntry.category == category)

        if start_date is not None:
            stmt = stmt.where(cast(JournalEntry.created_at, Date) >= start_date)

        if end_date is not None:
            stmt = stmt.where(cast(JournalEntry.created_at, Date) <= end_date)

        cursor_created_at: datetime | None = None
        cursor_id: uuid.UUID | None = None
        if cursor:
            cursor_created_at, cursor_id = self._decode_cursor(cursor)
            stmt = stmt.where(
                or_(
                    JournalEntry.created_at < cursor_created_at,
                    and_(
                        JournalEntry.created_at == cursor_created_at,
                        JournalEntry.id < cursor_id,
                    ),
                )
            )

        stmt = stmt.order_by(
            JournalEntry.created_at.desc(),
            JournalEntry.id.desc(),
        ).limit(limit)
        result = await self.db.execute(stmt)
        entries = list(result.scalars().all())

        next_cursor = None
        if len(entries) == limit:
            last_entry = entries[-1]
            next_cursor = self._encode_cursor(last_entry.created_at, last_entry.id)

        return entries, next_cursor

    async def delete_entry(self, entry: JournalEntry) -> None:
        await self.db.delete(entry)
        await self.db.commit()

    def _encode_cursor(self, created_at: datetime, entry_id: uuid.UUID) -> str:
        payload = {
            "created_at": created_at.isoformat(),
            "id": str(entry_id),
        }
        encoded = base64.urlsafe_b64encode(
            json.dumps(payload).encode("utf-8")
        ).decode("utf-8")
        return encoded

    def _decode_cursor(self, cursor: str) -> tuple[datetime, uuid.UUID]:
        try:
            payload_raw = base64.urlsafe_b64decode(cursor.encode("utf-8")).decode(
                "utf-8"
            )
            payload = json.loads(payload_raw)
            created_at = datetime.fromisoformat(payload["created_at"])
            entry_id = uuid.UUID(payload["id"])
            return created_at, entry_id
        except (KeyError, ValueError, TypeError, json.JSONDecodeError):
            raise ValidationException(message="Invalid cursor") from None
