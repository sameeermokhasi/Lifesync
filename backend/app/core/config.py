"""
LifeSync — Application Configuration
"""

import os
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql://lifesync:lifesync123@localhost:5432/lifesync"
    DATABASE_URL_ASYNC: str = "postgresql+asyncpg://lifesync:lifesync123@localhost:5432/lifesync"

    # Redis
    REDIS_URL: str = "redis://localhost:6379"

    # Kafka
    KAFKA_BOOTSTRAP_SERVERS: str = "localhost:9093"

    # AI
    GEMINI_API_KEY: str = "your_key_here"
    OPENAI_API_KEY: str = "your_key_here"

    # ML
    ML_MODEL_PATH: str = "./ml/models/saved"
    CONFIDENCE_THRESHOLD_DEFAULT: float = 0.75

    # Security
    JWT_SECRET: str = "lifesync-dev-secret-change-in-prod"

    # App
    ENVIRONMENT: str = "development"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
