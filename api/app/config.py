from enum import Enum
from pathlib import Path
from typing import Literal

from pydantic import Field, HttpUrl, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Environment(str, Enum):
    """Explicit environments supported by this service."""

    development = "development"
    staging = "staging"
    production = "production"


class Settings(BaseSettings):
    """Runtime configuration loaded once at startup."""

    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[1] / ".env",
        extra="ignore",
    )

    app_env: Environment
    port: int
    database_url: str = Field(min_length=1)
    jwt_secret: str = Field(min_length=32)
    cors_origin: HttpUrl
    log_level: Literal["debug", "info", "warning", "error"] = "info"

    @field_validator("port")
    @classmethod
    def validate_port(cls, value: int) -> int:
        if not 1 <= value <= 65535:
            raise ValueError("PORT must be an integer between 1 and 65535")
        return value

    @property
    def cors_allowed_origin(self) -> str:
        """Return the browser Origin form without a trailing slash."""
        return str(self.cors_origin).rstrip("/")


settings = Settings()
