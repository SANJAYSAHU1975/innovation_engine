from pydantic_settings import BaseSettings
from typing import List, Optional


class Settings(BaseSettings):
    """Application settings"""

    # App
    APP_NAME: str = "Innovation Engine - Data Crawler"
    DEBUG: bool = True
    LOG_LEVEL: str = "INFO"

    # Database
    DATABASE_URL: str = (
        "postgresql://postgres:postgres@localhost:5432/innovation_engine"
    )

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/0"

    # Rate Limiting
    RATE_LIMIT_CALLS: int = 10
    RATE_LIMIT_PERIOD: int = 60  # seconds
    REQUEST_TIMEOUT: int = 30
    MAX_RETRIES: int = 3

    # Crawler Settings
    USER_AGENT: str = "InnovationEngine/1.0 (Data Collector)"
    CONCURRENT_REQUESTS: int = 5
    DOWNLOAD_DELAY: int = 2  # seconds between requests

    # Embedding Model
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    EMBEDDING_DIM: int = 384  # Will be converted to 1536 via padding

    # API Keys (set in .env)
    NEWS_API_KEY: Optional[str] = None
    REDDIT_CLIENT_ID: Optional[str] = None
    REDDIT_CLIENT_SECRET: Optional[str] = None
    TWITTER_BEARER_TOKEN: Optional[str] = None
    SERP_API_KEY: Optional[str] = None
    PRODUCT_HUNT_TOKEN: Optional[str] = None

    # Scheduled Jobs (cron format)
    SCHEDULE_PROBLEMS: str = "0 */6 * * *"  # Every 6 hours
    SCHEDULE_TRENDS: str = "0 0 * * *"  # Daily at midnight
    SCHEDULE_TECH: str = "0 */3 * * *"  # Every 3 hours
    SCHEDULE_STORIES: str = "0 0 * * 0"  # Weekly on Sunday

    class Config:
        env_file = "../../../.env"
        case_sensitive = True


settings = Settings()
