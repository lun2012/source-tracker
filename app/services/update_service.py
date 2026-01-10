from typing import Dict, List, Optional
from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models.update import Update


class UpdateService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_updates(
        self,
        source_id: Optional[UUID] = None,
        unread_only: bool = False,
        limit: int = 50,
        offset: int = 0,
    ) -> List[Update]:
        query = select(Update).options(selectinload(Update.source))

        if source_id:
            query = query.where(Update.source_id == source_id)
        if unread_only:
            query = query.where(Update.is_read == False)  # noqa: E712

        query = query.order_by(Update.fetched_at.desc()).limit(limit).offset(offset)

        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_update(self, update_id: UUID) -> Optional[Update]:
        result = await self.db.execute(
            select(Update)
            .where(Update.id == update_id)
            .options(selectinload(Update.source))
        )
        return result.scalar_one_or_none()

    async def mark_as_read(self, update_id: UUID) -> Optional[Update]:
        update_obj = await self.get_update(update_id)
        if update_obj:
            update_obj.is_read = True
            await self.db.flush()
            await self.db.refresh(update_obj)
        return update_obj

    async def mark_all_as_read(self, source_id: Optional[UUID] = None) -> int:
        stmt = update(Update).where(Update.is_read == False).values(is_read=True)  # noqa: E712
        if source_id:
            stmt = stmt.where(Update.source_id == source_id)

        result = await self.db.execute(stmt)
        await self.db.flush()
        return result.rowcount

    async def get_unread_count(self, source_id: Optional[UUID] = None) -> int:
        query = select(func.count(Update.id)).where(Update.is_read == False)  # noqa: E712
        if source_id:
            query = query.where(Update.source_id == source_id)

        result = await self.db.execute(query)
        return result.scalar() or 0

    async def get_stats(self) -> Dict[str, int]:
        unread_count = await self.get_unread_count()

        total_query = select(func.count(Update.id))
        total_result = await self.db.execute(total_query)
        total_count = total_result.scalar() or 0

        return {
            "total": total_count,
            "unread": unread_count,
            "read": total_count - unread_count,
        }
