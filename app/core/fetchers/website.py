import httpx
import trafilatura

from app.config import settings
from app.core.fetchers.base import BaseFetcher, FetchedItem


class WebsiteFetcher(BaseFetcher):
    async def fetch(self, url: str, config: dict) -> list[FetchedItem]:
        """Fetch and extract content from a website page."""
        async with httpx.AsyncClient(timeout=settings.http_timeout) as client:
            response = await client.get(
                url,
                headers={"User-Agent": settings.user_agent},
                follow_redirects=True,
            )
            response.raise_for_status()

        html = response.text

        # Extract main content using trafilatura
        content = trafilatura.extract(
            html,
            include_links=False,
            include_images=False,
            include_tables=False,
        )

        # Extract metadata
        metadata = trafilatura.extract_metadata(html)

        title = "Untitled"
        author = None
        if metadata:
            title = metadata.title or "Untitled"
            author = metadata.author

        # Truncate summary
        summary = None
        if content:
            summary = content[:500] + "..." if len(content) > 500 else content

        return [
            FetchedItem(
                title=title,
                url=url,
                summary=summary,
                published_at=None,  # Website pages often don't have reliable dates
                metadata={"author": author},
            )
        ]
