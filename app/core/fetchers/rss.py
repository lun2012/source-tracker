from datetime import datetime
from time import mktime
from typing import Optional

import feedparser
import httpx

from app.config import settings
from app.core.fetchers.base import BaseFetcher, FetchedItem


class RSSFetcher(BaseFetcher):
    async def fetch(self, url: str, config: dict) -> list[FetchedItem]:
        """Fetch updates from an RSS/Atom feed."""
        async with httpx.AsyncClient(timeout=settings.http_timeout) as client:
            response = await client.get(
                url,
                headers={"User-Agent": settings.user_agent},
                follow_redirects=True,
            )
            response.raise_for_status()

        feed = feedparser.parse(response.text)

        items = []
        max_items = config.get("max_items", 50)

        for entry in feed.entries[:max_items]:
            published_at = self._parse_date(entry.get("published_parsed"))

            items.append(
                FetchedItem(
                    title=entry.get("title", "Untitled"),
                    url=entry.get("link", url),
                    summary=self._clean_summary(entry.get("summary")),
                    published_at=published_at,
                    metadata={
                        "author": entry.get("author"),
                        "tags": [tag.term for tag in entry.get("tags", [])],
                    },
                )
            )

        return items

    def _parse_date(self, time_struct) -> Optional[datetime]:
        """Parse feedparser's time struct to datetime."""
        if time_struct:
            try:
                return datetime.fromtimestamp(mktime(time_struct))
            except (TypeError, ValueError, OverflowError):
                return None
        return None

    def _clean_summary(self, summary: Optional[str]) -> Optional[str]:
        """Clean and truncate summary text."""
        if not summary:
            return None
        # Remove HTML tags (simple approach)
        import re

        clean = re.sub(r"<[^>]+>", "", summary)
        # Truncate to 500 chars
        if len(clean) > 500:
            clean = clean[:497] + "..."
        return clean.strip()
