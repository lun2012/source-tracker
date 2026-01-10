#!/bin/bash
set -e

# Run database migrations
echo "Running database migrations..."
alembic upgrade head

# Seed data if SEED_DATA=true and database is empty
if [ "$SEED_DATA" = "true" ]; then
    echo "Checking if seed data is needed..."
    python -m app.scripts.seed_data
fi

# Execute the main command (uvicorn, celery, etc.)
exec "$@"
