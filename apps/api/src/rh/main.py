"""FastAPI application factory.

Run locally with ``uvicorn rh.main:app --reload`` (from ``apps/api``).
Tests build fresh instances with :func:`create_app`.
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import rh.models  # noqa: F401 - register every ORM model before the first query
from rh import __version__
from rh.api.v1.router import api_router
from rh.core.config import Settings, get_settings
from rh.core.db import dispose_engine
from rh.core.errors import register_exception_handlers
from rh.core.logging import REQUEST_ID_HEADER, RequestContextMiddleware, configure_logging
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
]


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    configure_logging(settings.log_level)

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        yield
        await dispose_engine()

    app = FastAPI(
        title=settings.app_name,
        version=__version__,
        description=API_DESCRIPTION,
        openapi_tags=OPENAPI_TAGS,
        openapi_url=f"{settings.api_v1_prefix}/openapi.json",
        docs_url="/docs",
        redoc_url="/redoc",
        debug=settings.debug,
        lifespan=lifespan,
    )

    # Middleware: the last one added is the outermost. CORS wraps everything so
    # even error responses carry CORS headers; request context sits inside it.
    app.add_middleware(RequestContextMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=[REQUEST_ID_HEADER],
    )

    register_exception_handlers(app)

    app.include_router(health_root_router)
    app.include_router(api_router, prefix=settings.api_v1_prefix)
    return app


app = create_app()
