from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class FetchedItem:
    title: str
    url: str
    summary: Optional[str] = None
    published_at: Optional[datetime] = None
    metadata: dict = field(default_factory=dict)


class BaseFetcher(ABC):
    @abstractmethod
    async def fetch(self, url: str, config: dict) -> list[FetchedItem]:
        """Fetch updates from a source.

        Args:
            url: The source URL to fetch
            config: Source-specific configuration

        Returns:
            List of fetched items
        """
        pass
