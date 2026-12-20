"""FastAPI application factory.

Run locally with ``uvicorn rh.main:app --reload`` (from ``apps/api``).
Tests build fresh instances with :func:`create_app`.
"""

from __future__ import annotations

import re
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware

import rh.models  # noqa: F401 - register every ORM model before the first query
from rh import __version__
from rh.api.v1.router import api_router
from rh.core.config import Settings, get_settings
from rh.core.db import dispose_engine
from rh.core.errors import register_exception_handlers
from rh.core.logging import (
    CORRELATION_ID_HEADER,
    REQUEST_ID_HEADER,
    RequestContextMiddleware,
    configure_logging,
)
from rh.core.middleware import (
    BodySizeLimitMiddleware,
    NulCharacterGuardMiddleware,
    SecurityHeadersMiddleware,
)
from rh.core.ratelimit import build_rate_limiter
from rh.modules.health.api import root_router as health_root_router

API_DESCRIPTION = """
Core API of **RoadWatch**, the road hazard reporting platform.

## Conventions

* All endpoints are versioned under `/api/v1`. Resource paths are plural,
  kebab-case nouns, e.g. `/api/v1/reports`, `/api/v1/report-categories`.
* JSON bodies use **snake_case** field names. Timestamps are ISO-8601 with timezone (UTC).
* Request bodies reject unknown fields.
* Authenticated endpoints expect `Authorization: Bearer <access_token>`.
* Every response carries an `X-Request-ID` header (send your own to correlate logs).

## Pagination

List endpoints accept `?page=1&page_size=20` (`page_size` max 100) and return:

```json
{"items": [...], "total": 42, "page": 1, "page_size": 20}
```

## Errors

Every error uses one envelope, whatever the status code:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request validation failed.",
    "details": [{"field": "body.title", "message": "Field required", "type": "missing"}],
    "request_id": "3f2c..."
  }
}
```

| HTTP | code | meaning |
|---|---|---|
| 400 | `BAD_REQUEST` | Malformed request |
| 401 | `UNAUTHORIZED`, `INVALID_TOKEN`, `TOKEN_EXPIRED` | Missing or invalid credentials |
| 403 | `FORBIDDEN` | Authenticated but not allowed |
| 404 | `NOT_FOUND` | Resource or route does not exist |
| 405 | `METHOD_NOT_ALLOWED` | Wrong HTTP method |
| 409 | `CONFLICT` | State conflict / duplicate |
| 422 | `VALIDATION_ERROR` | Invalid input; see `details` |
| 429 | `RATE_LIMITED` | Too many requests |
| 500 | `INTERNAL_ERROR` | Unexpected server error |
| 503 | `SERVICE_UNAVAILABLE` | A dependency (e.g. database) is down |

Modules may define more specific codes (e.g. `EMAIL_TAKEN`); clients should
switch on `code`, never on `message`.
"""

OPENAPI_TAGS = [
    {"name": "health", "description": "Liveness and readiness probes."},
    {
        "name": "auth",
        "description": "Sign-up, sign-in (password or SMS OTP), token refresh and logout.",
    },
    {"name": "users", "description": "The current user's profile and user/role administration."},
    {"name": "report-categories", "description": "Hazard categories and subtypes (public)."},
    {
        "name": "reports",
        "description": "Submit, track and list road hazard reports. See docs/api/REPORTS.md.",
    },
    {"name": "media", "description": "Photo uploads for reports (presigned upload URLs)."},
    {
        "name": "web",
        "description": (
            "Routes for the web client (`/web/...`): camelCase JSON and cursor paging "
            "(`{data, page, meta}`). Same rules and services as the other routes."
        ),
    },
]


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    configure_logging(settings.log_level)

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncIterator[None]:
        yield
        close = getattr(application.state.rate_limiter, "close", None)
        if close is not None:
            await close()
        await dispose_engine()

    docs = settings.api_docs_enabled
    app = FastAPI(
        title=settings.app_name,
        version=__version__,
        description=API_DESCRIPTION,
        openapi_tags=OPENAPI_TAGS,
        # Off by default in production (ENABLE_API_DOCS): the schema is a map for attackers.
        openapi_url=f"{settings.api_v1_prefix}/openapi.json" if docs else None,
        docs_url="/docs" if docs else None,
        redoc_url="/redoc" if docs else None,
        debug=settings.debug,
        lifespan=lifespan,
    )
    app.state.rate_limiter = build_rate_limiter(settings)

    # Middleware: the last one added is the outermost. Request order:
    # CORS -> security headers -> request context (request id, access log, last-resort
    # 500) -> trusted hosts -> body size limit -> NUL guard -> routes. CORS wraps
    # everything so even error responses carry CORS headers.
    upload_path = re.compile(rf"^{re.escape(settings.api_v1_prefix)}/uploads/[^/]+/content$")
    app.add_middleware(NulCharacterGuardMiddleware)
    app.add_middleware(
        BodySizeLimitMiddleware,
        max_bytes=settings.max_request_body_bytes,
        overrides=[(upload_path, max(settings.max_upload_bytes, settings.max_request_body_bytes))],
    )
    if "*" not in settings.trusted_hosts:
        app.add_middleware(TrustedHostMiddleware, allowed_hosts=settings.trusted_hosts)
    app.add_middleware(RequestContextMiddleware)
    app.add_middleware(
        SecurityHeadersMiddleware,
        hsts_max_age=settings.hsts_max_age_seconds if settings.is_production else 0,
        docs_paths=frozenset({"/docs", "/redoc", "/docs/oauth2-redirect"}),
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        # Bearer tokens only, no cookies: credentialed CORS is never needed.
        allow_credentials=False,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=[
            "Authorization",
            "Content-Type",
            "X-Request-ID",
            "X-Client-Platform",
            "Idempotency-Key",
            "X-Organization-Id",
        ],
        expose_headers=[REQUEST_ID_HEADER, CORRELATION_ID_HEADER, "Retry-After"],
        max_age=600,
    )

    register_exception_handlers(app)

    app.include_router(health_root_router)
    app.include_router(api_router, prefix=settings.api_v1_prefix)
    return app


app = create_app()
