"""Structured JSON logging and the request-context middleware.

* :func:`configure_logging` installs a single JSON handler on the root logger
  (and routes uvicorn's loggers through it). Every log line is one JSON object
  with ``timestamp``, ``level``, ``logger``, ``message``, ``request_id`` and any
  ``extra={...}`` fields passed to the logging call.
* :class:`RequestContextMiddleware` (pure ASGI) assigns every request an ID
  (honours a well-formed incoming ``X-Request-ID`` header, otherwise generates
  one), exposes it via :func:`get_request_id` / ``request.state.request_id``,
  echoes it in the ``X-Request-ID`` response header and writes one access-log
  line per request (method, path, status, duration_ms, request_id). It is also
  the last line of defence for unhandled exceptions: they are logged with a
  traceback and turned into the standard 500 error body.

Usage in application code::

    import logging

    logger = logging.getLogger(__name__)
    logger.info("report created", extra={"report_id": str(report.id)})
"""

from __future__ import annotations

import json
import logging
import re
import sys
import time
import uuid
from contextvars import ContextVar
from datetime import UTC, datetime
from typing import Any

from starlette.datastructures import MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

REQUEST_ID_HEADER = "X-Request-ID"
#: Same value as ``X-Request-ID`` under the name the web client reads (audit F-24).
CORRELATION_ID_HEADER = "X-Correlation-ID"
_REQUEST_ID_RE = re.compile(r"^[A-Za-z0-9._\-]{1,128}$")

_request_id_ctx: ContextVar[str | None] = ContextVar("request_id", default=None)

access_logger = logging.getLogger("rh.access")
error_logger = logging.getLogger("rh.error")

# Attributes present on every LogRecord; anything else came from ``extra=``.
_RESERVED_RECORD_ATTRS = frozenset(
    vars(logging.LogRecord("", 0, "", 0, "", (), None)).keys()
    | {"message", "asctime", "color_message"}
)


def get_request_id() -> str | None:
    """Return the ID of the request currently being handled (or ``None``)."""
    return _request_id_ctx.get()


class JSONFormatter(logging.Formatter):
    """Render log records as single-line JSON objects."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "timestamp": datetime.fromtimestamp(record.created, tz=UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        request_id = getattr(record, "request_id", None) or get_request_id()
        if request_id:
            payload["request_id"] = request_id
        for key, value in record.__dict__.items():
            if key not in _RESERVED_RECORD_ATTRS and key not in payload:
                payload[key] = value
        if record.exc_info:
            payload["exc_info"] = self.formatException(record.exc_info)
        if record.stack_info:
            payload["stack_info"] = self.formatStack(record.stack_info)
        return json.dumps(payload, default=str, ensure_ascii=False)


def configure_logging(level: str = "INFO") -> None:
    """Install the JSON handler on the root logger. Safe to call repeatedly."""
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JSONFormatter())

    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(level)

    # Route uvicorn through the root JSON handler; our middleware writes the access log.
    for name in ("uvicorn", "uvicorn.error"):
        uv_logger = logging.getLogger(name)
        uv_logger.handlers = []
        uv_logger.propagate = True
    uv_access = logging.getLogger("uvicorn.access")
    uv_access.handlers = []
    uv_access.propagate = False
    uv_access.disabled = True


class RequestContextMiddleware:
    """Pure ASGI middleware: request ID, access log, and last-resort 500 handling."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request_id = _extract_request_id(scope) or uuid.uuid4().hex
        token = _request_id_ctx.set(request_id)
        scope.setdefault("state", {})["request_id"] = request_id

        start = time.perf_counter()
        status_code = 500
        response_started = False

        async def send_wrapper(message: Message) -> None:
            nonlocal status_code, response_started
            if message["type"] == "http.response.start":
                response_started = True
                status_code = message["status"]
                headers = MutableHeaders(scope=message)
                headers[REQUEST_ID_HEADER] = request_id
                headers[CORRELATION_ID_HEADER] = request_id
            await send(message)

        try:
            await self.app(scope, receive, send_wrapper)
        except Exception:
            error_logger.exception(
                "unhandled exception",
                extra={"method": scope.get("method"), "path": scope.get("path")},
            )
            if response_started:
                raise
            # Imported lazily to avoid an import cycle (errors -> logging).
            from rh.core.errors import internal_error_response

            await internal_error_response(request_id)(scope, receive, send_wrapper)
        finally:
            duration_ms = round((time.perf_counter() - start) * 1000, 2)
            access_logger.info(
                "%s %s %s",
                scope.get("method"),
                scope.get("path"),
                status_code,
                extra={
                    "method": scope.get("method"),
                    "path": scope.get("path"),
                    "status": status_code,
                    "duration_ms": duration_ms,
                    "client_ip": (scope.get("client") or (None,))[0],
                },
            )
            _request_id_ctx.reset(token)


def _extract_request_id(scope: Scope) -> str | None:
    wanted = REQUEST_ID_HEADER.lower().encode("latin-1")
    for name, value in scope.get("headers", []):
        if name == wanted:
            candidate = value.decode("latin-1").strip()
            return candidate if _REQUEST_ID_RE.match(candidate) else None
    return None
