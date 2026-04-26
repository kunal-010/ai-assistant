import base64
import hashlib
import json
import uuid
from datetime import UTC, date, datetime
from math import isfinite

from sqlalchemy import Date, and_, case, cast, func, literal, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.config import EmbeddingProvider
from src.core.embeddings.factory import (
    get_embedding_provider,
    resolve_embedding_provider_name,
)
from src.core.exceptions import NotFoundException, ValidationException
from src.models.journal_entries import JournalCategory, JournalEntry
from src.schemas.journal_entries import JournalEntryCreate

STOPWORDS = {
    # pronouns
    "i",
    "me",
    "my",
    "mine",
    "myself",
    "you",
    "your",
    "yours",
    "he",
    "she",
    "it",
    "they",
    "them",
    "their",
    # question / intent words
    "what",
    "when",
    "where",
    "why",
    "how",
    "which",
    # auxiliary / verbs
    "is",
    "am",
    "are",
    "was",
    "were",
    "be",
    "been",
    "being",
    "do",
    "does",
    "did",
    "have",
    "has",
    "had",
    # articles
    "a",
    "an",
    "the",
    # prepositions
    "to",
    "for",
    "of",
    "in",
    "on",
    "at",
    "by",
    "with",
    "about",
    "into",
    "over",
    "after",
    "before",
    "between",
    "under",
    # conjunctions
    "and",
    "or",
    "but",
    "so",
    "because",
    # fillers / common noise
    "just",
    "really",
    "very",
    "quite",
    "maybe",
    "also",
    "like",
    "thing",
    "things",
    # time/context noise (important for you)
    "today",
    "yesterday",
    "tomorrow",
    "now",
    # generic verbs (low signal)
    "go",
    "went",
    "gone",
    "come",
    "came",
    "get",
    "got",
    "make",
    "made",
    "take",
    "took",
    # diary-specific low-signal words
    "feel",
    "feeling",
    "felt",
    "think",
    "thinking",
    "thought",
    "know",
    "knew",
    # misc
    "again",
    "still",
    "even",
    "more",
    "most",
}

SIMILAR_ENTRIES_CANDIDATE_MULTIPLIER = 5
SIMILAR_ENTRIES_MIN_CANDIDATES = 25
SIMILAR_ENTRIES_RECENCY_BONUS = 0.01
SIMILAR_ENTRIES_RECENCY_WINDOW_DAYS = 30.0


def extract_keywords(query: str) -> str:
    words = query.lower().split()
    filtered = [word for word in words if word not in STOPWORDS and len(word) > 2]
    return " ".join(filtered)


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

        new_hash = hashlib.sha256(entry_in.content.encode("utf-8")).hexdigest()

        if existing_entry:
            current_utc_date = datetime.now(UTC).date()
            if existing_entry.created_at.date() != current_utc_date:
                raise ValidationException(
                    message="Journal entries can only be updated on the same day"
                )
            existing_entry.content = entry_in.content
            existing_entry.category = entry_in.category
            existing_entry.content_hash = new_hash
            existing_entry.updated_at = datetime.now(UTC)
            existing_entry.needs_embedding = True
            self.db.add(existing_entry)
            entry = existing_entry
        else:
            entry = JournalEntry(
                user_id=user_id,
                content=entry_in.content,
                category=entry_in.category,
                content_hash=new_hash,
                needs_embedding=True,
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

    async def search_entries(
        self,
        user_id: uuid.UUID,
        query: str,
        limit: int = 50,
    ) -> list[JournalEntry]:
        provider = get_embedding_provider()
        embeddings = await provider.generate_embeddings([query])
        query_vector = embeddings[0]

        # Rank entries by semantic similarity with a keyword boost.
        similarity_score = (
            1 - JournalEntry.embedding.cosine_distance(query_vector)
        ).label("similarity")
        clean_query = extract_keywords(query)
        if clean_query:
            keyword_boost = case(
                (
                    func.lower(JournalEntry.content).contains(clean_query),
                    0.1,
                ),
                else_=0.0,
            ).label("keyword_boost")
        else:
            keyword_boost = literal(0.0).label("keyword_boost")
        final_score = (similarity_score + keyword_boost).label("final_score")

        stmt = (
            select(
                JournalEntry,
                similarity_score,
                keyword_boost,
                final_score,
            )
            .where(
                JournalEntry.user_id == user_id,
                JournalEntry.embedding.is_not(None),
            )
            .order_by(
                final_score.desc(),
                JournalEntry.id.desc(),
            )
            .limit(limit)
        )

        result = await self.db.execute(stmt)
        candidates = result.all()
        if not candidates:
            return []

        min_similarity = min(row.similarity for row in candidates)
        max_similarity = max(row.similarity for row in candidates)
        if max_similarity == min_similarity:
            return [row[0] for row in candidates[:10]]

        threshold = (
            0.65
            if resolve_embedding_provider_name() == EmbeddingProvider.GEMINI
            else 0.0
        )
        results = [
            row[0]
            for row in candidates
            if ((row.similarity - min_similarity) / (max_similarity - min_similarity))
            > threshold
        ]
        return results[:10]

    async def get_similar_entries(
        self,
        user_id: uuid.UUID,
        entry_id: uuid.UUID,
        limit: int = 10,
    ) -> list[JournalEntry]:
        entry = await self.get_entry(entry_id=entry_id, user_id=user_id)
        if not entry:
            raise NotFoundException(message="Journal entry not found")

        if entry.embedding is None:
            return []

        similarity_distance = JournalEntry.embedding.cosine_distance(entry.embedding)
        similarity_score = (1 - similarity_distance).label("similarity")
        candidate_limit = max(
            limit * SIMILAR_ENTRIES_CANDIDATE_MULTIPLIER,
            SIMILAR_ENTRIES_MIN_CANDIDATES,
        )

        stmt = (
            select(JournalEntry, similarity_score)
            .where(
                JournalEntry.user_id == user_id,
                JournalEntry.id != entry.id,
                JournalEntry.embedding.is_not(None),
            )
            .order_by(
                similarity_distance.asc(),
                JournalEntry.id.desc(),
            )
            .limit(candidate_limit)
        )

        result = await self.db.execute(stmt)
        candidates = result.all()
        if not candidates:
            return []

        now = datetime.now(UTC)
        ranked_entries: list[tuple[float, float, JournalEntry]] = []
        for candidate, similarity in candidates:
            recency_bonus = self._calculate_recency_bonus(
                created_at=candidate.created_at,
                now=now,
            )
            ranked_entries.append((similarity + recency_bonus, similarity, candidate))

        ranked_entries.sort(
            key=lambda item: (
                item[0],
                item[1],
                item[2].created_at,
                item[2].id,
            ),
            reverse=True,
        )
        return [candidate for _, _, candidate in ranked_entries[:limit]]

    async def delete_entry(self, entry: JournalEntry) -> None:
        await self.db.delete(entry)
        await self.db.commit()

    def _encode_cursor(self, created_at: datetime, entry_id: uuid.UUID) -> str:
        payload = {
            "created_at": created_at.isoformat(),
            "id": str(entry_id),
        }
        encoded = base64.urlsafe_b64encode(json.dumps(payload).encode("utf-8")).decode(
            "utf-8"
        )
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

    def _calculate_recency_bonus(
        self,
        created_at: datetime,
        now: datetime,
    ) -> float:
        age_days = max((now - created_at).total_seconds() / 86400.0, 0.0)
        denominator = 1 + (age_days / SIMILAR_ENTRIES_RECENCY_WINDOW_DAYS)
        bonus = SIMILAR_ENTRIES_RECENCY_BONUS / denominator
        if not isfinite(bonus):
            return 0.0
        return bonus
