"""Application configuration.

All configuration comes from environment variables (or an ``.env`` file in the
working directory). Every setting is documented in ``apps/api/.env.example``.

Usage::

    from rh.core.config import get_settings

    settings = get_settings()

``get_settings()`` is cached; tests that need different values should call
``get_settings.cache_clear()`` after changing the environment, or override the
dependency on the app (``app.dependency_overrides[get_settings] = ...``).
"""

from __future__ import annotations

import json
from functools import lru_cache
from typing import Annotated, Literal

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

# Placeholder secret used for local development only. Production refuses to start with it.
INSECURE_DEFAULT_JWT_SECRET = "change-me-insecure-dev-secret-do-not-use-in-production"  # noqa: S105

Environment = Literal["development", "test", "production"]
LogLevel = Literal["CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG"]


class Settings(BaseSettings):
    """Typed application settings loaded from the environment / ``.env``."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # --- application -------------------------------------------------------
    environment: Environment = "development"
    debug: bool = False
    app_name: str = "RoadWatch API"
    api_v1_prefix: str = "/api/v1"
    log_level: LogLevel = "INFO"

    # --- database ----------------------------------------------------------
    database_url: str = "postgresql+asyncpg://roadwatch:roadwatch@localhost:5432/roadwatch"
    # Used by the test-suite only (tests/conftest.py swaps it in as database_url).
    test_database_url: str = (
        "postgresql+asyncpg://roadwatch:roadwatch@localhost:5432/roadwatch_test"
    )
    db_pool_size: int = Field(default=10, ge=1)
    db_max_overflow: int = Field(default=10, ge=0)
    db_echo: bool = False

    # --- HTTP --------------------------------------------------------------
    # Comma-separated ("http://a,http://b") or JSON list ('["http://a"]').
    cors_origins: Annotated[list[str], NoDecode] = Field(
        default_factory=lambda: ["http://localhost:3000", "http://localhost:8081"]
    )

    # --- auth / JWT --------------------------------------------------------
    jwt_secret_key: str = INSECURE_DEFAULT_JWT_SECRET
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = Field(default=15, ge=1)
    refresh_token_expire_days: int = Field(default=7, ge=1)

    # --- seeding (python -m rh.seed) ----------------------------------------
    # When both are set, the seed creates/updates an administrator account.
    seed_admin_email: str | None = None
    seed_admin_password: SecretStr | None = None

    @field_validator("cors_origins", mode="before")
    @classmethod
    def _parse_cors_origins(cls, value: object) -> object:
        if isinstance(value, str):
            stripped = value.strip()
            if stripped.startswith("["):
                return json.loads(stripped)
            return [origin.strip() for origin in stripped.split(",") if origin.strip()]
        return value

    @field_validator("log_level", mode="before")
    @classmethod
    def _upper_log_level(cls, value: object) -> object:
        return value.upper() if isinstance(value, str) else value

    @model_validator(mode="after")
    def _check_production_safety(self) -> Settings:
        if self.environment == "production":
            if self.jwt_secret_key == INSECURE_DEFAULT_JWT_SECRET or len(self.jwt_secret_key) < 32:
                raise ValueError(
                    "JWT_SECRET_KEY must be set to a strong secret (>= 32 chars) in production."
                )
            if self.debug:
                raise ValueError("DEBUG must be false in production.")
        return self

    @property
    def is_production(self) -> bool:
        return self.environment == "production"


@lru_cache
def get_settings() -> Settings:
    """Return the process-wide cached :class:`Settings` instance."""
    return Settings()
