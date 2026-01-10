# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Development Commands

### Docker (Recommended)
```bash
docker compose up -d                    # Start all services (migrations run automatically)
docker compose logs -f app              # View app logs
docker compose logs -f celery-worker    # View worker logs
docker compose down -v                  # Stop and remove volumes (fresh start)
```

Note: Migrations run automatically on startup via `docker/entrypoint.sh`. Sample data is seeded on first run (controlled by `SEED_DATA=true` in docker-compose.yml).

### Local Development (macOS)
```bash
# Prerequisites: Install and start PostgreSQL + Redis
brew install postgresql@15 redis
brew services start postgresql@15 redis
export PATH="/opt/homebrew/opt/postgresql@15/bin:$PATH"
createdb source_tracker

# Run the app
uvicorn app.main:app --reload           # Start FastAPI server (port 8000)
celery -A app.tasks.celery_app worker --loglevel=info  # Start Celery worker
celery -A app.tasks.celery_app beat --loglevel=info    # Start scheduler
```

### Database Migrations
```bash
alembic upgrade head                    # Apply all migrations
alembic revision --autogenerate -m "description"  # Create migration
alembic downgrade -1                    # Rollback one migration
```

## Architecture

**Stack**: FastAPI + SQLAlchemy (async) + Celery + Redis + PostgreSQL

**Request Flow**: API routes (`app/api/routes/`) → Services (`app/services/`) → Models (`app/db/models/`)

**Background Tasks**: Celery tasks in `app/tasks/pull_tasks.py` handle source fetching. Scheduled via Celery Beat (6 AM daily + hourly checks).

**Content Fetching**: Fetcher classes in `app/core/fetchers/` implement the `BaseFetcher` interface. Map source types to fetchers in `FETCHER_MAP` within `pull_tasks.py`.

**Frontend**: Server-rendered Jinja2 templates with HTMX for interactivity. Templates in `app/templates/`, styled with Tailwind CSS + DaisyUI via CDN.

## Key Patterns

- **Async DB Sessions**: Use `get_db()` dependency from `app/api/deps.py`. Auto-commits on success, rolls back on exception.
- **Deduplication**: Updates are deduplicated by SHA-256 hash of `{source_id}:{url}:{title}` stored in `content_hash` column.
- **Source Types**: Enum in `app/db/models/source.py` - RSS, WEBSITE, BLOG, PERSON. Add new types there and map to fetcher.
- **Python 3.9 Compatibility**: Use `Optional[X]` from typing instead of `X | None` syntax in function signatures exposed to FastAPI.
- **SQLAlchemy Enums**: Use `values_callable=lambda x: [e.value for e in x]` to ensure enum values (not names) are stored in PostgreSQL.

## Adding Features

**New source type**: Add to `SourceType` enum → Create fetcher in `app/core/fetchers/` → Add to `FETCHER_MAP`

**New API endpoint**: Add route in `app/api/routes/` → Use service layer for logic → Include router in `app/main.py`

**Schema changes**: Modify model → Run `alembic revision --autogenerate -m "msg"` → Review migration → `alembic upgrade head`
