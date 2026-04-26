import logging
from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.embeddings.factory import get_embedding_provider
from src.models.journal_entries import JournalEntry
from src.worker.base import BaseWorker

logger = logging.getLogger(__name__)


class JournalEntriesEmbeddingsWorker(BaseWorker):
    def __init__(self) -> None:
        super().__init__(name="JournalEntriesEmbeddingsWorker", interval=5.0)

    async def process(self, session: AsyncSession) -> None:
        cutoff_time = datetime.now(UTC) - timedelta(seconds=15)
        stmt = (
            select(JournalEntry)
            .where(
                JournalEntry.needs_embedding,
                JournalEntry.updated_at <= cutoff_time,
            )
            .limit(10)
        )
        result = await session.execute(stmt)
        entries = result.scalars().all()

        if not entries:
            return

        logger.info(f"Picked up {len(entries)} journal entries needing embeddings.")

        entries_to_generate = []
        for entry in entries:
            if entry.content_hash and entry.content_hash == entry.last_embedded_hash:
                entry.needs_embedding = False
            else:
                entries_to_generate.append(entry)

        if not entries_to_generate:
            session.add_all(entries)
            await session.commit()
            logger.info("All entries skipped (content hash unchanged).")
            return

        logger.info(
            "Generating embeddings for %s entries (skipped %s unchanged entries).",
            len(entries_to_generate),
            len(entries) - len(entries_to_generate),
        )

        try:
            # Generate embeddings
            provider = get_embedding_provider()
            contents = [entry.content for entry in entries_to_generate]
            embeddings = await provider.generate_embeddings(contents)

            # Update entries
            for i, entry in enumerate(entries_to_generate):
                entry.embedding = embeddings[i]
                entry.last_embedded_hash = entry.content_hash
                entry.needs_embedding = False
                entry.updated_at = datetime.now(UTC)

            session.add_all(entries)
            await session.commit()
            logger.info(
                "Successfully generated embeddings for %s journal entries.",
                len(entries_to_generate),
            )
        except Exception as exc:
            logger.error(f"Failed to generate embeddings: {exc}")
            await session.rollback()
