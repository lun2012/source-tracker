from pathlib import Path
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.services.source_service import SourceService
from app.services.update_service import UpdateService

router = APIRouter(tags=["pages"])

BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent
templates = Jinja2Templates(directory=BASE_DIR / "app" / "templates")


@router.get("/", response_class=HTMLResponse)
async def landing_page(
    request: Request,
    source_id: Optional[UUID] = None,
    db: AsyncSession = Depends(get_db),
):
    source_service = SourceService(db)
    update_service = UpdateService(db)

    sources = await source_service.list_sources()
    updates = await update_service.list_updates(source_id=source_id, limit=50)
    stats = await update_service.get_stats()

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "sources": sources,
            "updates": updates,
            "stats": stats,
            "selected_source_id": source_id,
        },
    )


@router.get("/sources", response_class=HTMLResponse)
async def sources_page(
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    service = SourceService(db)
    sources = await service.list_sources()

    return templates.TemplateResponse(
        "sources/list.html",
        {
            "request": request,
            "sources": sources,
        },
    )


@router.get("/sources/new", response_class=HTMLResponse)
async def new_source_page(request: Request):
    return templates.TemplateResponse(
        "sources/form.html",
        {
            "request": request,
            "source": None,
            "is_edit": False,
        },
    )


@router.get("/sources/{source_id}/edit", response_class=HTMLResponse)
async def edit_source_page(
    request: Request,
    source_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    service = SourceService(db)
    source = await service.get_source(source_id)

    if not source:
        from fastapi import HTTPException

        raise HTTPException(status_code=404, detail="Source not found")

    return templates.TemplateResponse(
        "sources/form.html",
        {
            "request": request,
            "source": source,
            "is_edit": True,
        },
    )
