import os
from pydantic_settings import BaseSettings
from typing import Optional, List


class Settings(BaseSettings):
    APP_NAME: str = "4S店智能口播脚本生成系统"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    DATABASE_URL: str = "sqlite:///./ai_script.db"
    REDIS_URL: str = "redis://localhost:6379/0"

    SECRET_KEY: str = "your-secret-key-change-in-production-please"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7

    ENCRYPTION_KEY: str = os.environ.get("ENCRYPTION_KEY", "FvNnXo9kR2qLmP8sT5wUyV3cA1bD4eF6gH0jI2kL=")

    UPLOAD_DIR: str = "uploads"
    EXPORT_DIR: str = "exports"
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024

    AI_DEFAULT_MODEL: str = "gpt-4"
    AI_MAX_TOKENS: int = 4096
    AI_TEMPERATURE: float = 0.7
    AI_RATE_LIMIT_PER_MINUTE: int = 5

    DEDUP_SIMILARITY_THRESHOLD: float = 0.85

    CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://localhost:3000"]

    class Config:
        env_file = ".env"


settings = Settings()
