"""The ``Idempotency-Key`` request header (audit F-18).

The web client sends its retry key in an ``Idempotency-Key`` header; the mobile app
sends ``client_request_id`` in the body. Routes that support idempotent retries
accept either, through :func:`resolve_idempotency_key`::

    async def create(body: ReportCreate, idempotency_key: IdempotencyKeyHeader = None):
        key = resolve_idempotency_key(idempotency_key, body.client_request_id)

Sending both with different values is a client bug and gets 422
``IDEMPOTENCY_KEY_MISMATCH`` rather than silently picking one.
"""

from __future__ import annotations

from typing import Annotated

from fastapi import Header

from rh.core.errors import ValidationAppError

IDEMPOTENCY_KEY_HEADER = "Idempotency-Key"
MAX_IDEMPOTENCY_KEY_LENGTH = 64

IdempotencyKeyHeader = Annotated[
    str | None,
    Header(
        alias=IDEMPOTENCY_KEY_HEADER,
        min_length=1,
        max_length=MAX_IDEMPOTENCY_KEY_LENGTH,
        description=(
            "Optional retry key (e.g. a UUID), an alias for `client_request_id`. "
            "If both are sent they must be equal."
        ),
    ),
]


def resolve_idempotency_key(header_value: str | None, body_value: str | None) -> str | None:
    """The effective key from the header and/or the body; 422 if they disagree."""
    header_value = header_value.strip() if header_value else None
    if header_value and body_value and header_value != body_value:
        raise ValidationAppError(
            "Idempotency-Key and client_request_id differ.",
            code="IDEMPOTENCY_KEY_MISMATCH",
            details=[
                {
                    "field": "header.Idempotency-Key",
                    "message": "Must equal client_request_id when both are sent.",
                }
            ],
        )
    return header_value or body_value
