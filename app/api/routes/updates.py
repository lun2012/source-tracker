from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.api.schemas.update import UpdateResponse, UpdateStats
from app.services.update_service import UpdateService

router = APIRouter(prefix="/api/updates", tags=["updates"])


@router.get("", response_model=list[UpdateResponse])
async def list_updates(
    source_id: Optional[UUID] = None,
    unread_only: bool = False,
    limit: int = 50,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
):
    service = UpdateService(db)
    return await service.list_updates(
        source_id=source_id,
        unread_only=unread_only,
        limit=limit,
        offset=offset,
    )


@router.get("/stats", response_model=UpdateStats)
async def get_stats(db: AsyncSession = Depends(get_db)):
    service = UpdateService(db)
    return await service.get_stats()


@router.patch("/{update_id}/read", response_model=UpdateResponse)
async def mark_as_read(
    update_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    service = UpdateService(db)
    update = await service.mark_as_read(update_id)
    if not update:
        from fastapi import HTTPException

        raise HTTPException(status_code=404, detail="Update not found")
    return update


@router.patch("/mark-all-read")
async def mark_all_as_read(
    source_id: Optional[UUID] = None,
    db: AsyncSession = Depends(get_db),
):
    service = UpdateService(db)
    count = await service.mark_all_as_read(source_id=source_id)
    return {"marked_read": count}
