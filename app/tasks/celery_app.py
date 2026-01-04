from celery import Celery
from celery.schedules import crontab

from app.config import settings

celery_app = Celery(
    "source_tracker",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=["app.tasks.pull_tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300,  # 5 minutes max per task
    worker_prefetch_multiplier=1,  # Fair scheduling
    broker_connection_retry_on_startup=True,
)

# Beat schedule for periodic tasks
celery_app.conf.beat_schedule = {
    "pull-all-sources-daily": {
        "task": "app.tasks.pull_tasks.pull_all_sources",
        "schedule": crontab(hour=6, minute=0),  # Run at 6 AM UTC daily
    },
    "pull-due-sources-hourly": {
        "task": "app.tasks.pull_tasks.pull_due_sources",
        "schedule": crontab(minute=0),  # Run every hour
    },
}
