import asyncio
import hashlib
from datetime import datetime, timedelta

from sqlalchemy import select

from app.core.fetchers import RSSFetcher, WebsiteFetcher
from app.db.models.source import Source, SourceType
from app.db.models.update import Update
from app.db.session import AsyncSessionLocal
from app.tasks.celery_app import celery_app

# Map source types to fetchers
FETCHER_MAP = {
    SourceType.RSS: RSSFetcher(),
    SourceType.WEBSITE: WebsiteFetcher(),
    SourceType.BLOG: RSSFetcher(),  # Most blogs have RSS
    SourceType.PERSON: WebsiteFetcher(),  # Personal sites use website fetcher
}


def run_async(coro):
    """Helper to run async code in Celery tasks."""
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


@celery_app.task(bind=True, max_retries=3)
def pull_source(self, source_id: str):
    """Pull updates from a single source."""
    try:
        run_async(_pull_source_async(source_id))
    except Exception as exc:
        self.retry(exc=exc, countdown=60 * (self.request.retries + 1))


async def _pull_source_async(source_id: str):
    async with AsyncSessionLocal() as db:
        # Get source
        result = await db.execute(select(Source).where(Source.id == source_id))
        source = result.scalar_one_or_none()

        if not source or not source.is_active:
            return

        fetcher = FETCHER_MAP.get(source.source_type)
        if not fetcher:
            return

        try:
            items = await fetcher.fetch(source.url, source.config)

            for item in items:
                # Generate content hash for deduplication
                content_hash = hashlib.sha256(
                    f"{source.id}:{item.url}:{item.title}".encode()
                ).hexdigest()

                # Check if update already exists
                existing = await db.execute(
                    select(Update).where(
                        Update.source_id == source.id,
                        Update.content_hash == content_hash,
                    )
                )
                if existing.scalar_one_or_none():
                    continue

                # Create new update
                update = Update(
                    source_id=source.id,
                    title=item.title,
                    url=item.url,
                    content_hash=content_hash,
                    summary=item.summary,
                    published_at=item.published_at,
                    metadata_=item.metadata or {},
                )
                db.add(update)

            # Update source status
            source.last_checked_at = datetime.utcnow()
            source.last_error = None
            await db.commit()

        except Exception as e:
            source.last_error = str(e)
            await db.commit()
            raise


@celery_app.task
def pull_all_sources():
    """Pull updates from all active sources (daily task)."""
    run_async(_pull_all_sources_async())


async def _pull_all_sources_async():
    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(Source).where(Source.is_active == True)  # noqa: E712
        )
        sources = result.scalars().all()

        for source in sources:
            pull_source.delay(str(source.id))


@celery_app.task
def pull_due_sources():
    """Pull sources that are due for checking (hourly task)."""
    run_async(_pull_due_sources_async())


async def _pull_due_sources_async():
    async with AsyncSessionLocal() as db:
        now = datetime.utcnow()
        result = await db.execute(
            select(Source).where(
                Source.is_active == True,  # noqa: E712
            )
        )
        sources = result.scalars().all()

        for source in sources:
            # Check if enough time has passed since last check
            if source.last_checked_at:
                hours_since = (now - source.last_checked_at).total_seconds() / 3600
                if hours_since < source.check_interval_hours:
                    continue

            pull_source.delay(str(source.id))
