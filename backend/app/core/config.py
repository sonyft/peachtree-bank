"""
Application Configuration

This module contains all configuration settings for the FastAPI application.
Settings are loaded from environment variables with sensible defaults.
"""

from typing import List, Union
import json

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.

    Attributes:
        DATABASE_URL: PostgreSQL or SQLite connection string
        SECRET_KEY: JWT secret key for token signing
        ALGORITHM: Algorithm used for JWT tokens (HS256)
        ACCESS_TOKEN_EXPIRE_MINUTES: Token expiration time in minutes
        ALLOWED_ORIGINS: CORS allowed origins (frontend URL)
    """

    # Database Configuration
    DATABASE_URL: str = "sqlite:///./peachtree_bank.db"

    # Security Configuration
    SECRET_KEY: str = "your-secret-key-change-in-production-min-32-chars"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # Environment
    ENVIRONMENT: str = "development"

    # CORS Configuration
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",  # React dev server
        "http://localhost:3001",  # Alternative port
        "http://127.0.0.1:3000",
    ]

    @field_validator("ALLOWED_ORIGINS", mode="before")
    @classmethod
    def parse_allowed_origins(cls, v: Union[str, List[str]]) -> List[str]:
        """
        Parse ALLOWED_ORIGINS from various formats:
        - JSON array string: '["http://localhost:3000"]'
        - Comma-separated string: 'http://localhost:3000,http://localhost:80'
        - List: ["http://localhost:3000"]
        """
        if isinstance(v, list):
            return v
        if isinstance(v, str):
            # Try to parse as JSON first
            try:
                parsed = json.loads(v)
                if isinstance(parsed, list):
                    return parsed
            except (json.JSONDecodeError, ValueError):
                pass
            # If not JSON, treat as comma-separated string
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        return v

    # Pydantic v2 settings configuration
    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
    )


# Create global settings instance
settings = Settings()
