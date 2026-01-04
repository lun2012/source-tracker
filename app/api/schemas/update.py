from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel


class SourceSummary(BaseModel):
    id: UUID
    name: str
    source_type: str

    class Config:
        from_attributes = True


class UpdateResponse(BaseModel):
    id: UUID
    source_id: UUID
    title: str
    url: str
    summary: Optional[str]
    published_at: Optional[datetime]
    fetched_at: datetime
    is_read: bool
    source: Optional[SourceSummary] = None

    class Config:
        from_attributes = True


class UpdateStats(BaseModel):
    total: int
    unread: int
    read: int
