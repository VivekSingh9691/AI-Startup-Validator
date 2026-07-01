"""
Application settings loaded from environment variables.

Uses pydantic-settings so values in `.env` are validated at startup.
Invalid or missing required secrets fail fast instead of breaking at runtime.
"""

from functools import lru_cache

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central configuration for the API server."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # Application metadata
    APP_NAME: str = "AI Startup Validator"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False

    # Routing
    API_V1_PREFIX: str = "/api/v1"

    # Database — SQLAlchemy connection string (postgresql://user:pass@host:port/db)
    DATABASE_URL: str = (
        "postgresql://postgres:postgres@localhost:5432/startup_validator"
    )
    DB_ECHO: bool = False  # Log every SQL statement when True (useful in DEBUG)
    DB_POOL_SIZE: int = 5  # Persistent connections kept open in the pool
    DB_MAX_OVERFLOW: int = 10  # Extra connections allowed under load

    # JWT authentication
    JWT_SECRET_KEY: str = "change-me-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # CORS — stored as a list after parsing the env string
    CORS_ORIGINS: list[str] = ["http://localhost:3000"]

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: str | list[str]) -> list[str]:
        """Allow CORS_ORIGINS=http://a.com,http://b.com in .env files."""
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value


@lru_cache
def get_settings() -> Settings:
    """Cached settings instance — avoids re-reading .env on every request."""
    return Settings()


# Convenience alias used across the codebase
settings = get_settings()
