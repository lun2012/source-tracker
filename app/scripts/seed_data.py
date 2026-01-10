"""
Seed the database with sample data for development.
Only seeds if the database is empty.
"""
import asyncio
import hashlib
from datetime import datetime, timezone

from sqlalchemy import select

from app.db.models.source import Source, SourceType
from app.db.models.update import Update
from app.db.session import AsyncSessionLocal


def generate_content_hash(source_id: str, url: str, title: str) -> str:
    """Generate content hash for deduplication."""
    content = f"{source_id}:{url}:{title}"
    return hashlib.sha256(content.encode()).hexdigest()


SAMPLE_SOURCES = [
    {
        "name": "Hacker News",
        "url": "https://news.ycombinator.com/rss",
        "source_type": SourceType.RSS,
        "description": "Tech news and discussions from Y Combinator",
        "check_interval_hours": 1,
    },
    {
        "name": "TechCrunch",
        "url": "https://techcrunch.com/feed/",
        "source_type": SourceType.RSS,
        "description": "Technology industry news",
        "check_interval_hours": 2,
    },
    {
        "name": "The Verge",
        "url": "https://www.theverge.com/rss/index.xml",
        "source_type": SourceType.RSS,
        "description": "Technology, science, art, and culture",
        "check_interval_hours": 2,
    },
]


async def seed_database():
    """Seed database with sample data if empty."""
    async with AsyncSessionLocal() as session:
        # Check if sources already exist
        result = await session.execute(select(Source).limit(1))
        existing = result.scalar_one_or_none()

        if existing:
            print("Database already has data, skipping seed.")
            return

        print("Seeding database with sample data...")

        # Create sources
        sources = []
        for source_data in SAMPLE_SOURCES:
            source = Source(**source_data)
            session.add(source)
            sources.append(source)

        await session.flush()  # Get IDs assigned

        # Create sample updates for the first source
        sample_updates = [
            {
                "title": "Welcome to Source Tracker",
                "url": "https://example.com/welcome",
                "summary": "This is a sample update to help you get started with Source Tracker.",
                "published_at": datetime.now(timezone.utc),
            },
            {
                "title": "Getting Started Guide",
                "url": "https://example.com/getting-started",
                "summary": "Learn how to add sources and track updates from your favorite websites.",
                "published_at": datetime.now(timezone.utc),
            },
        ]

        for update_data in sample_updates:
            content_hash = generate_content_hash(
                str(sources[0].id),
                update_data["url"],
                update_data["title"]
            )
            update = Update(
                source_id=sources[0].id,
                content_hash=content_hash,
                **update_data
            )
            session.add(update)

        await session.commit()
        print(f"Seeded {len(sources)} sources and {len(sample_updates)} sample updates.")


if __name__ == "__main__":
    asyncio.run(seed_database())
