"""
Centralized application configuration.

Loads settings from environment variables and .env files using pydantic-settings.
All configuration is immutable after initialization — no global mutable state.

Extension Points:
    - Add new setting groups as nested classes or new fields.
    - Future AI, storage, or auth settings go here.
"""

from pathlib import Path
from functools import lru_cache

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables and .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- Application ---
    app_name: str = "journal-converter"
    app_version: str = "3.0.0"
    app_env: str = "development"
    debug: bool = False

    # --- Server ---
    host: str = "0.0.0.0"
    port: int = 8000
    workers: int = 1

    # --- Database ---
    database_url: str = "sqlite+aiosqlite:///./data/journal_converter.db"

    # --- Logging ---
    log_level: str = "INFO"
    log_format: str = "json"  # "json" or "text"
    log_file: str = "logs/app.log"

    # --- File Storage ---
    upload_dir: str = "./data/uploads"
    max_upload_size_mb: int = 50
    allowed_extensions: str = ".pdf,.docx,.doc,.tex,.md,.txt"

    # --- Template System ---
    template_dir: str = "./data/templates"

    # --- AI Module (future — placeholders) ---
    ai_provider: str | None = None
    ai_api_key: str | None = None
    ai_model: str | None = None
    ai_max_tokens: int = 4096
    ai_temperature: float = 0.0
    embedding_model: str | None = None

    # -------------------------------------------------------------------------
    # Computed properties
    # -------------------------------------------------------------------------

    @property
    def is_development(self) -> bool:
        """Check if running in development mode."""
        return self.app_env == "development"

    @property
    def is_production(self) -> bool:
        """Check if running in production mode."""
        return self.app_env == "production"

    @property
    def upload_path(self) -> Path:
        """Resolved upload directory path."""
        return Path(self.upload_dir).resolve()

    @property
    def template_path(self) -> Path:
        """Resolved template directory path."""
        return Path(self.template_dir).resolve()

    @property
    def allowed_extensions_list(self) -> list[str]:
        """Parsed list of allowed file extensions."""
        return [ext.strip() for ext in self.allowed_extensions.split(",") if ext.strip()]

    @property
    def max_upload_size_bytes(self) -> int:
        """Max upload size in bytes."""
        return self.max_upload_size_mb * 1024 * 1024

    # -------------------------------------------------------------------------
    # Validators
    # -------------------------------------------------------------------------

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Ensure log level is valid."""
        valid_levels = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        upper = v.upper()
        if upper not in valid_levels:
            msg = f"Invalid log level '{v}'. Must be one of {valid_levels}"
            raise ValueError(msg)
        return upper


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """
    Get cached application settings.

    Returns a singleton Settings instance. The lru_cache ensures the .env file
    is only read once during the application lifecycle.
    """
    return Settings()
