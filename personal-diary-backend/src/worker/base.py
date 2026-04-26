import asyncio
import logging
from contextlib import suppress

from sqlalchemy.ext.asyncio import AsyncSession

from src.database.session import async_session_factory

logger = logging.getLogger(__name__)


class BaseWorker:
    """
    Base worker class that manages an infinite loop and gracefully shuts down.
    A single AsyncSession is reused per worker to avoid session recreation overhead.
    """

    def __init__(self, name: str, interval: float = 1.0) -> None:
        self.name = name
        self.interval = interval
        self._stop_event = asyncio.Event()
        self._task: asyncio.Task | None = None

    async def start(self) -> None:
        """Start the background worker task."""
        logger.info(f"Starting worker: {self.name}")
        self._stop_event.clear()
        self._task = asyncio.create_task(self._run_loop())

    async def stop(self) -> None:
        """Gracefully stop the background worker task."""
        logger.info(f"Stopping worker: {self.name}")
        self._stop_event.set()
        if self._task:
            await self._task
            self._task = None
        logger.info(f"Worker {self.name} stopped.")

    async def _run_loop(self) -> None:
        """The main execution loop."""
        # Reuse a single database session for the lifetime of this worker loop
        async with async_session_factory() as session:
            while not self._stop_event.is_set():
                try:
                    await self.process(session)
                    # Commit to ensure any changes are flushed and locks are released
                    await session.commit()
                    # Expire the long-lived session state between ticks to avoid
                    # stale data and identity-map memory growth.
                    session.expire_all()
                except Exception as exc:
                    logger.error(f"Worker {self.name} encountered an error: {exc}")
                    await session.rollback()

                # Sleep but keep loop responsive to stop_event
                with suppress(asyncio.TimeoutError):
                    await asyncio.wait_for(
                        self._stop_event.wait(), timeout=self.interval
                    )

    async def process(self, session: AsyncSession) -> None:
        """
        Subclasses must implement this method.
        It executes every tick using the reused db session.
        """
        raise NotImplementedError
