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
import re
from functools import lru_cache
from typing import Annotated, Literal

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

# Placeholder secret used for local development only. Production refuses to start with it.
INSECURE_DEFAULT_JWT_SECRET = "change-me-insecure-dev-secret-do-not-use-in-production"  # noqa: S105

Environment = Literal["development", "test", "production"]
#: HMAC algorithms only: the key is a shared secret, so an asymmetric or ``none``
#: algorithm would be a misconfiguration (algorithm confusion).
JwtAlgorithm = Literal["HS256", "HS384", "HS512"]
#: ``"<count>/<seconds>"``, e.g. ``"10/60"`` = 10 requests per 60 seconds.
_RATE_RE = re.compile(r"^\s*(\d+)\s*/\s*(\d+)\s*$")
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
    # Host header allow-list (comma list / JSON list). ``*`` disables the check; set the
    # real API host names in production (e.g. ``api.roadwatch.gh``).
    trusted_hosts: Annotated[list[str], NoDecode] = Field(default_factory=lambda: ["*"])
    # Absolute base URL clients use to reach this API (scheme + host, no path). Used to
    # build absolute URLs in responses (local upload URLs) instead of trusting the
    # request's Host header.
    public_base_url: str = "http://localhost:8000"
    # Swagger UI (/docs), ReDoc (/redoc) and the OpenAPI JSON. Default: on, except in
    # production.
    enable_api_docs: bool | None = None
    # Largest accepted request body (JSON). Upload content (PUT /uploads/{id}/content)
    # is limited by MAX_UPLOAD_BYTES instead.
    max_request_body_bytes: int = Field(default=1_048_576, ge=1024)
    # Strict-Transport-Security max-age sent in production (0 disables the header).
    hsts_max_age_seconds: int = Field(default=31_536_000, ge=0)

    # --- rate limiting -------------------------------------------------------
    # "<count>/<seconds>" per client IP, account identifier or user (see rh.core.ratelimit).
    # The in-memory backend is per process: with N workers the effective limit is N x.
    # Use "redis" (REDIS_URL) whenever more than one API process runs.
    rate_limit_enabled: bool = True
    rate_limit_backend: Literal["memory", "redis"] = "memory"
    redis_url: str = "redis://localhost:6379/0"
    redis_timeout_seconds: float = Field(default=1.0, gt=0, le=30)
    rate_limit_login_ip: str = "20/300"
    rate_limit_login_account: str = "10/900"
    rate_limit_register_ip: str = "10/3600"
    rate_limit_otp_request_ip: str = "10/3600"
    rate_limit_otp_verify_ip: str = "30/900"
    rate_limit_refresh_ip: str = "60/300"
    rate_limit_reports_user: str = "20/3600"
    rate_limit_uploads_user: str = "60/3600"
    # Two-step login (staff): wrong codes per account, and all 2FA calls per client IP.
    rate_limit_mfa_user: str = "5/900"
    rate_limit_mfa_ip: str = "30/900"
    # Account emails (verification, password reset, invitations): requests per client IP,
    # requests per email address, code submissions per IP and wrong codes per address.
    rate_limit_account_request_ip: str = "20/3600"
    rate_limit_account_request_email: str = "5/3600"
    rate_limit_account_confirm_ip: str = "30/900"
    rate_limit_account_failures_email: str = "10/3600"
    # Public enquiry form (web, no account): per client IP.
    rate_limit_enquiry_ip: str = "5/3600"

    # --- auth / JWT --------------------------------------------------------
    jwt_secret_key: str = INSECURE_DEFAULT_JWT_SECRET
    # Master key for data encrypted or hashed at rest (staff TOTP secrets, recovery
    # codes, SMS codes; rh.core.keys). Separate from JWT_SECRET_KEY so rotating the
    # token key does not force every staff member to set up two-step login again.
    # Empty = derive from JWT_SECRET_KEY (development/test only; required in production).
    data_encryption_key: str = ""
    jwt_algorithm: JwtAlgorithm = "HS256"
    # ``iss`` / ``aud`` claims, checked on every token. The audience defaults to
    # ``roadwatch:<ENVIRONMENT>``, so a staging token is refused in production even if
    # the two ever shared a JWT_SECRET_KEY.
    jwt_issuer: str = Field(default="roadwatch-api", min_length=1, max_length=200)
    jwt_audience: str = Field(default="", max_length=200)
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
    # Per-phone caps over a sliding window (default 1 hour), across all codes: limits
    # SMS cost abuse and stops "request a new code" from resetting the attempt limit.
    otp_window_seconds: int = Field(default=3600, ge=60, le=7 * 24 * 3600)
    otp_max_sends_per_window: int = Field(default=5, ge=1, le=100)
    otp_max_failed_per_window: int = Field(default=10, ge=1, le=100)
    password_min_length: int = Field(default=10, ge=8, le=128)
    # Refuse breached/common passwords (rh.modules.auth.breached): "off", "local" (built-in
    # list), "hibp" (+ Have I Been Pwned range API, k-anonymity). Empty = "hibp" in
    # production, "local" elsewhere.
    password_breach_check: Literal["", "off", "local", "hibp"] = ""
    # Two-step login (TOTP) for staff: lifetime of the challenge token returned by a
    # correct staff password (time to open the authenticator app and type the code).
    mfa_challenge_ttl_seconds: int = Field(default=300, ge=60, le=1800)
    # Account emails (rh.modules.accounts): "console" logs the message (development/test
    # only - refused in production with 503 EMAIL_UNAVAILABLE). No real provider yet.
    email_provider: Literal["console", "none"] = "console"
    email_verification_ttl_seconds: int = Field(default=1800, ge=60, le=24 * 3600)
    password_reset_ttl_seconds: int = Field(default=900, ge=60, le=3600)
    staff_invitation_ttl_seconds: int = Field(default=72 * 3600, ge=3600, le=14 * 24 * 3600)
    account_code_max_attempts: int = Field(default=5, ge=1, le=20)

    @field_validator("cors_origins", "trusted_hosts", mode="before")
    @classmethod
    def _parse_str_list(cls, value: object) -> object:
        if isinstance(value, str):
            stripped = value.strip()
            if stripped.startswith("["):
                return json.loads(stripped)
            return [origin.strip() for origin in stripped.split(",") if origin.strip()]
        return value

    @field_validator("public_base_url")
    @classmethod
    def _check_public_base_url(cls, value: str) -> str:
        value = value.strip().rstrip("/")
        if not re.match(r"^https?://[^/\s?#]+$", value):
            raise ValueError("PUBLIC_BASE_URL must be scheme + host, e.g. https://api.example.gh")
        return value

    @field_validator(
        "rate_limit_login_ip",
        "rate_limit_login_account",
        "rate_limit_register_ip",
        "rate_limit_otp_request_ip",
        "rate_limit_otp_verify_ip",
        "rate_limit_refresh_ip",
        "rate_limit_reports_user",
        "rate_limit_uploads_user",
        "rate_limit_mfa_user",
        "rate_limit_mfa_ip",
        "rate_limit_account_request_ip",
        "rate_limit_account_request_email",
        "rate_limit_account_confirm_ip",
        "rate_limit_account_failures_email",
        "rate_limit_enquiry_ip",
    )
    @classmethod
    def _check_rate(cls, value: str) -> str:
        match = _RATE_RE.match(value)
        if not match or int(match.group(1)) < 1 or int(match.group(2)) < 1:
            raise ValueError("Rate limits must look like '<count>/<seconds>', e.g. '10/60'.")
        return f"{int(match.group(1))}/{int(match.group(2))}"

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
            if (
                len(self.data_encryption_key) < 32
                or self.data_encryption_key == self.jwt_secret_key
            ):
                raise ValueError(
                    "DATA_ENCRYPTION_KEY must be a strong secret (>= 32 chars) in production, "
                    "different from JWT_SECRET_KEY."
                )
            if self.debug:
                raise ValueError("DEBUG must be false in production.")
            if "*" in self.cors_origins:
                raise ValueError("CORS_ORIGINS must list explicit origins in production (no '*').")
        return self

    @property
    def token_audience(self) -> str:
        """The ``aud`` claim value (``JWT_AUDIENCE`` or ``roadwatch:<ENVIRONMENT>``)."""
        return self.jwt_audience or f"roadwatch:{self.environment}"

    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    @property
    def api_docs_enabled(self) -> bool:
        if self.enable_api_docs is None:
            return not self.is_production
        return self.enable_api_docs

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
    # How clients upload to S3: "post" (presigned POST form - the store itself refuses
    # files larger than the declared size; AWS S3, MinIO) or "put" (presigned PUT - no
    # size limit at the store, checked afterwards at /complete; use only for stores
    # without POST support such as Cloudflare R2, together with the cleanup job and a
    # bucket lifecycle rule).
    storage_upload_method: Literal["post", "put"] = "post"
    # Uploads never attached to a report are deleted (file + row) by the cleanup job
    # (python -m rh.modules.media.cleanup) after this many hours.
    upload_unattached_retention_hours: int = Field(default=24, ge=1, le=24 * 30)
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

    @field_validator(
        "storage_bucket",
        "storage_endpoint_url",
        "storage_region",
        "enable_api_docs",
        mode="before",
    )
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
