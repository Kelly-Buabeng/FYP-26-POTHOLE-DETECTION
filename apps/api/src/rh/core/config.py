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

    # --- Auth / OTP ----------------------------------------------------------
    # SMS gateway used for phone OTP codes: "console" logs the code (development/test
    # only - rh.modules.auth.sms.get_sms_sender refuses it in production with 503
    # SMS_UNAVAILABLE); "hubtel" / "arkesel" are documented stubs in
    # rh/modules/auth/sms.py until a gateway account exists.
    sms_provider: Literal["console", "hubtel", "arkesel"] = "console"
    otp_ttl_seconds: int = Field(default=300, ge=30, le=3600)
    otp_max_attempts: int = Field(default=5, ge=1, le=20)
    # Minimum seconds between two OTP requests for the same phone number.
    otp_resend_seconds: int = Field(default=60, ge=0, le=3600)
    password_min_length: int = Field(default=10, ge=8, le=128)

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

    # --- Reports / media storage ------------------------------------------
    # Photo requirement: categories may have ``requires_photo=true`` but the image upload
    # flow is completed next sprint. While this is false, POST /reports does not enforce
    # it; set REPORTS_REQUIRE_PHOTO=true to reject such reports with 422 PHOTO_REQUIRED.
    reports_require_photo: bool = False
    # ``local``: files under STORAGE_LOCAL_DIR, uploaded through the API itself
    # (PUT /api/v1/uploads/{media_id}/content) - development and tests only.
    # ``s3``: any S3-compatible store (AWS S3, Cloudflare R2, MinIO) via presigned URLs.
    # Credentials come from boto3's standard chain (AWS_ACCESS_KEY_ID /
    # AWS_SECRET_ACCESS_KEY env vars, instance role, ...), never from these settings.
    storage_backend: Literal["local", "s3"] = "local"
    storage_local_dir: str = "var/uploads"
    storage_bucket: str | None = None
    storage_endpoint_url: str | None = None  # e.g. https://<account>.r2.cloudflarestorage.com
    storage_region: str | None = None
    upload_url_ttl_seconds: int = Field(default=600, ge=30, le=7 * 24 * 3600)
    download_url_ttl_seconds: int = Field(default=300, ge=30, le=7 * 24 * 3600)
    max_upload_bytes: int = Field(default=10_485_760, ge=1)
    # Comma-separated ("image/jpeg,image/png") or JSON list.
    allowed_upload_content_types: Annotated[list[str], NoDecode] = Field(
        default_factory=lambda: ["image/jpeg", "image/png", "image/webp"]
    )

    @field_validator("allowed_upload_content_types", mode="before")
    @classmethod
    def _parse_upload_content_types(cls, value: object) -> object:
        if isinstance(value, str):
            stripped = value.strip()
            if stripped.startswith("["):
                value = json.loads(stripped)
            else:
                value = [item for item in stripped.split(",") if item.strip()]
        if isinstance(value, list):
            return [str(item).strip().lower() for item in value]
        return value

    @field_validator("storage_bucket", "storage_endpoint_url", "storage_region", mode="before")
    @classmethod
    def _empty_storage_to_none(cls, value: object) -> object:
        return None if isinstance(value, str) and not value.strip() else value

    @model_validator(mode="after")
    def _check_storage(self) -> Settings:
        if self.storage_backend == "s3" and not self.storage_bucket:
            raise ValueError("STORAGE_BUCKET is required when STORAGE_BACKEND=s3.")
        return self


@lru_cache
def get_settings() -> Settings:
    """Return the process-wide cached :class:`Settings` instance."""
    return Settings()
