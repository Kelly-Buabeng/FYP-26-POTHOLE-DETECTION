"""Application exceptions and the global exception handlers.

Raise these from services or routes; never build error JSON by hand::

    from rh.core.errors import NotFoundError

    raise NotFoundError("Report not found", details=[{"field": "report_id", "message": "..."}])

Every error response - whatever raised it - has the same shape::

    {"error": {"code": "NOT_FOUND", "message": "...", "details": [...] | null,
               "request_id": "..."}}

Add a new subclass (or pass ``code=`` explicitly) when the client needs to
tell a failure apart, e.g. ``ConflictError("...", code="EMAIL_TAKEN")``.
"""

from __future__ import annotations

import logging
from collections.abc import Sequence
from http import HTTPStatus
from typing import Any

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from rh.core.logging import get_request_id

logger = logging.getLogger(__name__)

DetailsInput = Sequence[dict[str, Any]] | None


class AppError(Exception):
    """Base class for expected, client-facing errors."""

    status_code: int = 400
    code: str = "BAD_REQUEST"
    message: str = "Bad request."

    def __init__(
        self,
        message: str | None = None,
        *,
        code: str | None = None,
        details: DetailsInput = None,
        status_code: int | None = None,
        headers: dict[str, str] | None = None,
    ) -> None:
        self.message = message or self.message
        self.code = code or self.code
        self.status_code = status_code or self.status_code
        self.details = list(details) if details is not None else None
        self.headers = headers
        super().__init__(self.message)


class NotFoundError(AppError):
    status_code = 404
    code = "NOT_FOUND"
    message = "Resource not found."


class ConflictError(AppError):
    status_code = 409
    code = "CONFLICT"
    message = "Resource conflict."


class UnauthorizedError(AppError):
    """401 - missing/invalid credentials. Adds ``WWW-Authenticate: Bearer``."""

    status_code = 401
    code = "UNAUTHORIZED"
    message = "Authentication required."

    def __init__(self, message: str | None = None, **kwargs: Any) -> None:
        kwargs.setdefault("headers", {"WWW-Authenticate": "Bearer"})
        super().__init__(message, **kwargs)


class ForbiddenError(AppError):
    status_code = 403
    code = "FORBIDDEN"
    message = "You do not have permission to perform this action."


class ValidationAppError(AppError):
    """422 raised by business-rule validation (beyond what Pydantic checks)."""

    status_code = 422
    code = "VALIDATION_ERROR"
    message = "Request validation failed."


class TooManyRequestsError(AppError):
    """429 - the client must slow down. Pass ``retry_after`` (seconds) to send ``Retry-After``."""

    status_code = 429
    code = "RATE_LIMITED"
    message = "Too many requests. Try again later."

    def __init__(
        self, message: str | None = None, *, retry_after: int | None = None, **kwargs: Any
    ) -> None:
        if retry_after is not None:
            kwargs.setdefault("headers", {"Retry-After": str(max(int(retry_after), 1))})
        super().__init__(message, **kwargs)


class PayloadTooLargeError(AppError):
    """413 - the request (or a declared upload) is larger than allowed."""

    status_code = 413
    code = "PAYLOAD_TOO_LARGE"
    message = "Payload too large."


class UnsupportedMediaTypeError(AppError):
    """415 - the content type (of the body or of a declared upload) is not accepted."""

    status_code = 415
    code = "UNSUPPORTED_MEDIA_TYPE"
    message = "Unsupported media type."


class ServiceUnavailableError(AppError):
    status_code = 503
    code = "SERVICE_UNAVAILABLE"
    message = "Service temporarily unavailable."


# Codes used when Starlette/FastAPI raise HTTPException (e.g. unknown route -> 404).
_HTTP_STATUS_CODES: dict[int, str] = {
    400: "BAD_REQUEST",
    401: "UNAUTHORIZED",
    403: "FORBIDDEN",
    404: "NOT_FOUND",
    405: "METHOD_NOT_ALLOWED",
    409: "CONFLICT",
    413: "PAYLOAD_TOO_LARGE",
    415: "UNSUPPORTED_MEDIA_TYPE",
    422: "VALIDATION_ERROR",
    429: "RATE_LIMITED",
    500: "INTERNAL_ERROR",
    503: "SERVICE_UNAVAILABLE",
}


def error_payload(
    code: str,
    message: str,
    details: DetailsInput = None,
    request_id: str | None = None,
) -> dict[str, Any]:
    return {
        "error": {
            "code": code,
            "message": message,
            "details": jsonable_encoder(list(details)) if details is not None else None,
            "request_id": request_id if request_id is not None else get_request_id(),
        }
    }


def error_response(
    status_code: int,
    code: str,
    message: str,
    details: DetailsInput = None,
    headers: dict[str, str] | None = None,
    request_id: str | None = None,
) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content=error_payload(code, message, details, request_id),
        headers=headers,
    )


def internal_error_response(request_id: str | None = None) -> JSONResponse:
    """The generic 500 body. Never includes exception text or tracebacks."""
    return error_response(
        500, "INTERNAL_ERROR", "An unexpected error occurred.", request_id=request_id
    )


def _request_id(request: Request) -> str | None:
    return getattr(request.state, "request_id", None) or get_request_id()


async def app_error_handler(request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, AppError)  # noqa: S101 - registered for AppError only
    if exc.status_code >= 500:
        logger.error("app error %s: %s", exc.code, exc.message)
    return error_response(
        exc.status_code,
        exc.code,
        exc.message,
        exc.details,
        headers=exc.headers,
        request_id=_request_id(request),
    )


async def validation_error_handler(request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, RequestValidationError)  # noqa: S101
    details = [
        {
            "field": ".".join(str(part) for part in err.get("loc", ())) or None,
            "message": err.get("msg", "Invalid value."),
            "type": err.get("type"),
        }
        for err in exc.errors()
    ]
    return error_response(
        422,
        "VALIDATION_ERROR",
        "Request validation failed.",
        details,
        request_id=_request_id(request),
    )


async def http_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, StarletteHTTPException)  # noqa: S101
    code = _HTTP_STATUS_CODES.get(exc.status_code, f"HTTP_{exc.status_code}")
    if isinstance(exc.detail, str) and exc.detail:
        message = exc.detail
    else:
        try:
            message = HTTPStatus(exc.status_code).phrase
        except ValueError:
            message = "HTTP error."
    return error_response(
        exc.status_code,
        code,
        message,
        headers=getattr(exc, "headers", None),
        request_id=_request_id(request),
    )


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    # Normally RequestContextMiddleware catches these first; this is a safety net.
    logger.exception("unhandled exception", exc_info=exc)
    return internal_error_response(_request_id(request))


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppError, app_error_handler)
    app.add_exception_handler(RequestValidationError, validation_error_handler)
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)
