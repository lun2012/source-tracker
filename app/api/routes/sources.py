from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.api.schemas.source import SourceCreate, SourceResponse, SourceUpdate
from app.services.source_service import SourceService

router = APIRouter(prefix="/api/sources", tags=["sources"])


@router.get("", response_model=list[SourceResponse])
async def list_sources(
    active_only: bool = False,
    db: AsyncSession = Depends(get_db),
):
    service = SourceService(db)
    return await service.list_sources(active_only=active_only)


@router.post("", response_model=SourceResponse, status_code=status.HTTP_201_CREATED)
async def create_source(
    data: SourceCreate,
    db: AsyncSession = Depends(get_db),
):
    service = SourceService(db)
    return await service.create_source(
        name=data.name,
        url=str(data.url),
        source_type=data.source_type,
        description=data.description,
        check_interval_hours=data.check_interval_hours,
        config=data.config,
    )


@router.get("/{source_id}", response_model=SourceResponse)
async def get_source(
    source_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    service = SourceService(db)
    source = await service.get_source(source_id)
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
    return source


@router.put("/{source_id}", response_model=SourceResponse)
async def update_source(
    source_id: UUID,
    data: SourceUpdate,
    db: AsyncSession = Depends(get_db),
):
    service = SourceService(db)
    update_data = data.model_dump(exclude_unset=True)
    if "url" in update_data and update_data["url"]:
        update_data["url"] = str(update_data["url"])

    source = await service.update_source(source_id, **update_data)
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
    return source


@router.delete("/{source_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_source(
    source_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    service = SourceService(db)
    deleted = await service.delete_source(source_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Source not found")


@router.post("/{source_id}/pull", status_code=status.HTTP_202_ACCEPTED)
async def trigger_pull(
    source_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    service = SourceService(db)
    source = await service.get_source(source_id)
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")

    # Import here to avoid circular imports
    from app.tasks.pull_tasks import pull_source

    pull_source.delay(str(source_id))
    return {"message": "Pull task queued", "source_id": str(source_id)}
