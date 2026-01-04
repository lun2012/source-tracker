from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.config import settings
from app.api.routes import sources, updates, pages

BASE_DIR = Path(__file__).resolve().parent.parent

app = FastAPI(
    title=settings.app_name,
    debug=settings.debug,
)

# Mount static files
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

# Templates
templates = Jinja2Templates(directory=BASE_DIR / "app" / "templates")

# Include API routes
app.include_router(sources.router)
app.include_router(updates.router)
app.include_router(pages.router)


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
