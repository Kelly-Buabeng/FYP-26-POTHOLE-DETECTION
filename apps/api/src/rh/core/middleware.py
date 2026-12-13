"""Security middleware (pure ASGI): request body size limit and response security headers.

Both are installed by ``rh.main.create_app``; see docs/security/SECURITY_REVIEW.md.
"""

from __future__ import annotations

import re

from starlette.datastructures import MutableHeaders
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from rh.core.errors import error_response


class RequestBodyTooLarge(StarletteHTTPException):
    """Raised from ``receive()`` once a streamed body exceeds the limit.

    A Starlette ``HTTPException`` so that FastAPI's body parsing re-raises it unchanged
    and the standard handler renders the ``413 PAYLOAD_TOO_LARGE`` envelope.
    """

    def __init__(self, limit: int) -> None:
        super().__init__(413, f"Request body is larger than the allowed {limit} bytes.")


class BodySizeLimitMiddleware:
    """Reject request bodies larger than ``max_bytes`` without buffering them.

    * A ``Content-Length`` above the limit is answered with 413 before the app runs.
    * Chunked / unannounced bodies are counted while the app reads them; the read that
      crosses the limit raises :class:`RequestBodyTooLarge` (413).

    ``overrides`` maps compiled path regexes to a different limit (the local upload
    endpoint accepts ``MAX_UPLOAD_BYTES``).
    """

    def __init__(
        self,
        app: ASGIApp,
        *,
        max_bytes: int,
        overrides: list[tuple[re.Pattern[str], int]] | None = None,
    ) -> None:
        self.app = app
        self.max_bytes = max_bytes
        self.overrides = overrides or []

    def _limit_for(self, path: str) -> int:
        for pattern, limit in self.overrides:
            if pattern.match(path):
                return limit
        return self.max_bytes

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        limit = self._limit_for(scope.get("path", ""))
        for name, value in scope.get("headers", []):
            if name == b"content-length":
                try:
                    declared = int(value)
                except ValueError:
                    declared = -1
                if declared < 0 or declared > limit:
                    message = (
                        f"Request body is larger than the allowed {limit} bytes."
                        if declared >= 0
                        else "Invalid Content-Length header."
                    )
                    status = 413 if declared >= 0 else 400
                    code = "PAYLOAD_TOO_LARGE" if declared >= 0 else "BAD_REQUEST"
                    await error_response(status, code, message)(scope, receive, send)
                    return
                break

        received = 0

        async def limited_receive() -> Message:
            nonlocal received
            message = await receive()
            if message["type"] == "http.request":
                received += len(message.get("body", b""))
                if received > limit:
                    raise RequestBodyTooLarge(limit)
            return message

        await self.app(scope, limited_receive, send)


class NulCharacterGuardMiddleware:
    """Reject URLs whose path or query string contains NUL (U+0000) with 400.

    PostgreSQL cannot store or compare that character, so a ``%00`` in a path or query
    parameter (``/reports/RW-2026%00``, ``?search=a%00b``) reached the database and became
    a 500 with a traceback (RW-SEC-14). Request bodies are checked by ``RequestModel``.
    """

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] == "http" and (
            "\x00" in scope.get("path", "") or b"%00" in scope.get("query_string", b"").lower()
        ):
            await error_response(
                400, "BAD_REQUEST", "The URL must not contain NUL (%00) characters."
            )(scope, receive, send)
            return
        await self.app(scope, receive, send)


#: Strict policy for API (JSON) responses: nothing may be loaded, framed or run.
API_CSP = "default-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"
#: Swagger UI / ReDoc load scripts and styles from a CDN; only forbid framing there.
DOCS_CSP = "frame-ancestors 'none'"


class SecurityHeadersMiddleware:
    """Add defensive response headers.

    * every response: ``X-Content-Type-Options: nosniff``, ``X-Frame-Options: DENY``,
      ``Referrer-Policy: no-referrer``, ``Cross-Origin-Resource-Policy: same-site``,
      ``Content-Security-Policy`` (strict, or ``frame-ancestors`` only on the docs pages);
    * ``Cache-Control: no-store`` on API responses (tokens and personal data must not be
      stored by browsers or shared caches) unless the route set its own;
    * ``Strict-Transport-Security`` when ``hsts_max_age`` > 0 (production only).

    Headers a route already set are left alone.
    """

    def __init__(
        self,
        app: ASGIApp,
        *,
        hsts_max_age: int = 0,
        docs_paths: frozenset[str] = frozenset(),
    ) -> None:
        self.app = app
        self.hsts_max_age = hsts_max_age
        self.docs_paths = docs_paths

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        path = scope.get("path", "")
        is_docs = path in self.docs_paths or path.startswith("/docs/")

        async def send_wrapper(message: Message) -> None:
            if message["type"] == "http.response.start":
                headers = MutableHeaders(scope=message)
                headers.setdefault("X-Content-Type-Options", "nosniff")
                headers.setdefault("X-Frame-Options", "DENY")
                headers.setdefault("Referrer-Policy", "no-referrer")
                headers.setdefault("Cross-Origin-Resource-Policy", "same-site")
                headers.setdefault("Content-Security-Policy", DOCS_CSP if is_docs else API_CSP)
                if not is_docs:
                    headers.setdefault("Cache-Control", "no-store")
                if self.hsts_max_age > 0:
                    headers.setdefault(
                        "Strict-Transport-Security",
                        f"max-age={self.hsts_max_age}; includeSubDomains",
                    )
            await send(message)

        await self.app(scope, receive, send_wrapper)
