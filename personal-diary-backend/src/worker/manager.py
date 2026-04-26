import asyncio
import logging

from src.worker.base import BaseWorker
from src.worker.journal_embeddings import JournalEntriesEmbeddingsWorker

logger = logging.getLogger(__name__)


class WorkerManager:
    """
    Manages the lifecycle of multiple background workers.
    """

    def __init__(self) -> None:
        self.workers: list[BaseWorker] = []

    def add_worker(self, worker: BaseWorker) -> None:
        self.workers.append(worker)

    async def start_all(self) -> None:
        """Start all registered workers concurrently."""
        if not self.workers:
            return

        logger.info(f"Starting {len(self.workers)} workers...")
        await asyncio.gather(*(w.start() for w in self.workers))

    async def stop_all(self) -> None:
        """Stop all workers concurrently and wait for them to finish."""
        if not self.workers:
            return

        logger.info(f"Stopping {len(self.workers)} workers...")
        await asyncio.gather(*(w.stop() for w in self.workers))

# Global singleton manager used by FastAPI lifespan
worker_manager = WorkerManager()
worker_manager.add_worker(JournalEntriesEmbeddingsWorker())
