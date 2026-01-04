from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, HttpUrl

from app.db.models.source import SourceType


class SourceBase(BaseModel):
    name: str
    url: HttpUrl
    source_type: SourceType
    description: Optional[str] = None
    check_interval_hours: int = 24
    config: dict = {}


class SourceCreate(SourceBase):
    pass


class SourceUpdate(BaseModel):
    name: Optional[str] = None
    url: Optional[HttpUrl] = None
    source_type: Optional[SourceType] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None
    check_interval_hours: Optional[int] = None
    config: Optional[dict] = None


class SourceResponse(BaseModel):
    id: UUID
    name: str
    url: str
    source_type: SourceType
    description: Optional[str]
    is_active: bool
    check_interval_hours: int
    last_checked_at: Optional[datetime]
    last_error: Optional[str]
    config: dict
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
