# Source Tracker

A single-user application to track updates from websites, blogs, RSS feeds, and personal sites.

## Features

- Track updates from RSS/Atom feeds, websites, blogs, and personal sites
- Clean, modern UI with real-time updates
- Daily scheduled pulls with configurable intervals
- Mark updates as read/unread
- Source management (add, edit, delete)

## Tech Stack

- **Backend**: Python 3.11+, FastAPI
- **Database**: PostgreSQL with SQLAlchemy (async)
- **Task Queue**: Celery with Redis
- **Parsing**: feedparser, trafilatura, BeautifulSoup
- **Frontend**: Jinja2 templates, HTMX, Tailwind CSS, DaisyUI

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Python 3.11+ (for local development)

### Running with Docker

1. Clone the repository and navigate to the project directory

2. Start all services:
   ```bash
   docker compose up -d
   ```

   Migrations run automatically on startup, and sample data is seeded for new databases.

3. Open http://localhost:8000 in your browser

4. View logs:
   ```bash
   docker compose logs -f app
   ```

### Windows Setup

1. Install [Docker Desktop for Windows](https://docs.docker.com/desktop/install/windows-install/)

2. Enable WSL 2 backend (recommended for better performance):
   - Open Docker Desktop Settings → General → "Use the WSL 2 based engine"

3. Clone the repository:
   ```powershell
   git clone <repository-url>
   cd lus-assistant
   ```

4. Start all services:
   ```powershell
   docker compose up -d
   ```

5. Open http://localhost:8000 in your browser

### Local Development

1. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Start PostgreSQL and Redis (via Docker):
   ```bash
   docker-compose up -d db redis
   ```

4. Copy and configure environment:
   ```bash
   cp .env.example .env
   # Edit .env with your local settings
   ```

5. Run migrations:
   ```bash
   alembic upgrade head
   ```

6. Start the development server:
   ```bash
   uvicorn app.main:app --reload
   ```

7. In a separate terminal, start Celery worker:
   ```bash
   celery -A app.tasks.celery_app worker --loglevel=info
   ```

8. (Optional) Start Celery beat for scheduled tasks:
   ```bash
   celery -A app.tasks.celery_app beat --loglevel=info
   ```

## API Endpoints

### Sources
- `GET /api/sources` - List all sources
- `POST /api/sources` - Create a new source
- `GET /api/sources/{id}` - Get source details
- `PUT /api/sources/{id}` - Update a source
- `DELETE /api/sources/{id}` - Delete a source
- `POST /api/sources/{id}/pull` - Trigger immediate pull

### Updates
- `GET /api/updates` - List updates (with filters)
- `GET /api/updates/stats` - Get update statistics
- `PATCH /api/updates/{id}/read` - Mark as read
- `PATCH /api/updates/mark-all-read` - Mark all as read

## Project Structure

```
lus-assistant/
├── app/
│   ├── api/          # API routes and schemas
│   ├── core/         # Fetchers for different source types
│   ├── db/           # Database models and session
│   ├── services/     # Business logic
│   ├── tasks/        # Celery tasks
│   └── templates/    # Jinja2 templates
├── static/           # CSS and JS assets
├── migrations/       # Alembic migrations
├── docker-compose.yml
└── requirements.txt
```

## License

MIT
