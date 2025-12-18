"""
Application Settings
Pydantic settings for environment variable management with validation.
"""

import sys
from functools import lru_cache
from pathlib import Path
from typing import Optional

from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Get the backend directory (where .env file lives)
BACKEND_DIR = Path(__file__).parent.parent.parent
ENV_FILE = BACKEND_DIR / ".env"


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=str(ENV_FILE) if ENV_FILE.exists() else ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = "AI-Native Textbook API"
    app_version: str = "1.0.0"
    debug: bool = False
    log_level: str = "INFO"

    # Database (Neon PostgreSQL)
    database_url: str = "postgresql://localhost/textbook"

    # Qdrant Vector Database
    qdrant_url: str = "http://localhost:6333"
    qdrant_api_key: Optional[str] = None
    qdrant_collection: str = "chapter_chunks"

    # Authentication
    jwt_secret: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expiration_hours: int = 24

    # CORS
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"

    # Translation (Google Translate)
    google_translate_api_key: Optional[str] = None

    # LLM Configuration (OpenAI-compatible)
    openai_api_key: Optional[str] = None
    openai_base_url: Optional[str] = None  # For OpenAI-compatible APIs
    llm_model: str = "gpt-4o-mini"  # Default model
    llm_max_tokens: int = 1000
    llm_temperature: float = 0.7

    # Rate Limiting
    rate_limit_requests: int = 100
    rate_limit_period: int = 60  # seconds

    @property
    def cors_origins_list(self) -> list[str]:
        """Parse CORS origins from comma-separated string."""
        return [origin.strip() for origin in self.cors_origins.split(",")]

    @property
    def database_url_async(self) -> str:
        """Convert database URL to async version for asyncpg."""
        url = self.database_url
        if url.startswith("postgresql://"):
            url = url.replace("postgresql://", "postgresql+asyncpg://", 1)
        # Remove sslmode parameter as asyncpg uses 'ssl' instead
        # Keep the connection working by removing incompatible params
        if "?" in url:
            base, params = url.split("?", 1)
            # Filter out sslmode and channel_binding params
            param_list = params.split("&")
            filtered_params = [p for p in param_list if not p.startswith(("sslmode=", "channel_binding="))]
            if filtered_params:
                url = base + "?" + "&".join(filtered_params)
            else:
                url = base
        return url

    @field_validator("jwt_secret")
    @classmethod
    def validate_jwt_secret(cls, v: str) -> str:
        """Validate JWT secret is not the default in production."""
        if v == "change-me-in-production":
            import os
            if os.getenv("DEBUG", "false").lower() != "true":
                print(
                    "WARNING: Using default JWT_SECRET. "
                    "Set a secure value in production!",
                    file=sys.stderr
                )
        return v

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Validate log level is valid."""
        valid_levels = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        if v.upper() not in valid_levels:
            raise ValueError(f"log_level must be one of {valid_levels}")
        return v.upper()

    @model_validator(mode="after")
    def validate_production_settings(self) -> "Settings":
        """Validate settings for production environment."""
        if not self.debug:
            warnings = []

            # Check for required production settings
            if self.jwt_secret == "change-me-in-production":
                warnings.append("JWT_SECRET should be changed from default")

            if "localhost" in self.database_url:
                warnings.append("DATABASE_URL appears to be using localhost")

            if "localhost" in self.qdrant_url and self.qdrant_api_key is None:
                warnings.append("QDRANT_URL is localhost without API key")

            if warnings:
                print(
                    f"Production configuration warnings:\n"
                    + "\n".join(f"  - {w}" for w in warnings),
                    file=sys.stderr
                )

        return self


def validate_required_services() -> dict[str, bool]:
    """
    Validate that required external services are configured.

    Returns:
        Dictionary of service names and their configuration status
    """
    settings = get_settings()

    return {
        "database": not settings.database_url.startswith("postgresql://localhost"),
        "qdrant": settings.qdrant_api_key is not None or "localhost" not in settings.qdrant_url,
        "jwt": settings.jwt_secret != "change-me-in-production",
        "llm": settings.openai_api_key is not None,
        "translation": settings.google_translate_api_key is not None,
    }


def print_startup_info() -> None:
    """Print configuration info at startup."""
    settings = get_settings()
    services = validate_required_services()

    print("=" * 50)
    print(f"{settings.app_name} v{settings.app_version}")
    print("=" * 50)
    print(f"Debug Mode: {settings.debug}")
    print(f"Log Level: {settings.log_level}")
    print()
    print("Service Configuration:")
    for service, configured in services.items():
        status = "[OK]" if configured else "[X]"
        print(f"  {status} {service}")
    print("=" * 50)


@lru_cache
def get_settings() -> Settings:
    """
    Get cached settings instance.

    Uses lru_cache to ensure settings are only loaded once.
    """
    return Settings()


# Global settings instance
settings = get_settings()
