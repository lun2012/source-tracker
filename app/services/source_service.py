from typing import List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models.source import Source, SourceType


class SourceService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_sources(self, active_only: bool = False) -> List[Source]:
        query = select(Source)
        if active_only:
            query = query.where(Source.is_active == True)  # noqa: E712
        result = await self.db.execute(query.order_by(Source.name))
        return list(result.scalars().all())

    async def get_source(self, source_id: UUID) -> Optional[Source]:
        result = await self.db.execute(
            select(Source)
            .where(Source.id == source_id)
            .options(selectinload(Source.updates))
        )
        return result.scalar_one_or_none()

    async def create_source(
        self,
        name: str,
        url: str,
        source_type: SourceType,
        description: Optional[str] = None,
        check_interval_hours: int = 24,
        config: Optional[dict] = None,
    ) -> Source:
        source = Source(
            name=name,
            url=url,
            source_type=source_type,
            description=description,
            check_interval_hours=check_interval_hours,
            config=config or {},
        )
        self.db.add(source)
        await self.db.flush()
        await self.db.refresh(source)
        return source

    async def update_source(self, source_id: UUID, **kwargs) -> Optional[Source]:
        source = await self.get_source(source_id)
        if source:
            for key, value in kwargs.items():
                if hasattr(source, key) and value is not None:
                    setattr(source, key, value)
            await self.db.flush()
            await self.db.refresh(source)
        return source

    async def delete_source(self, source_id: UUID) -> bool:
        source = await self.get_source(source_id)
        if source:
            await self.db.delete(source)
            await self.db.flush()
            return True
        return False
