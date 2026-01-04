from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/source_tracker"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # Celery
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/2"

    # App settings
    app_name: str = "Source Tracker"
    debug: bool = False

    # HTTP client settings
    http_timeout: int = 30
    user_agent: str = "SourceTracker/1.0"

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
