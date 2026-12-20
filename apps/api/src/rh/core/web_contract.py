"""The web client's contract: camelCase JSON and a cursor-paged envelope (audit F-02, F-03).

Only routes under ``/api/v1/web`` use these helpers. Every other route keeps the
snake_case fields and ``page``/``page_size`` pagination of ``rh.core.schemas`` (the
mobile app depends on them). Business logic is shared: web routes call the same
services and only change the shape here.

Envelope, as the web's zod schema expects (``apps/web/src/services/contracts.ts``)::

    {"data": [...],
     "page": {"nextCursor": "..." | null, "total": 42 | null},
     "meta": {"correlationId": "...", "asOf": "...Z", "quality": "complete",
              "source": "service"}}

Query parameters: ``cursor`` (opaque), ``limit`` (1-100, default 20), ``sort``
(``updatedAt:desc`` default, or ``updatedAt:asc``). Cursors are keyset positions
``(updated_at, id)``; they are not secret, and a malformed or foreign cursor is a
422 ``INVALID_CURSOR``.
"""

from __future__ import annotations

import base64
import binascii
import json
import uuid
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum
from typing import Annotated, Any, Literal

from fastapi import Depends, Query
from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel
from sqlalchemy import Select, and_, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import InstrumentedAttribute

from rh.core.errors import ValidationAppError
from rh.core.logging import get_request_id
from rh.core.schemas import RequestModel

WEB_DEFAULT_LIMIT = 20
WEB_MAX_LIMIT = 100
MAX_CURSOR_LENGTH = 200


class CamelModel(BaseModel):
    """Response models of the web routes: camelCase JSON, built from Python names."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, from_attributes=True)


class CamelRequestModel(RequestModel):
    """Request bodies of the web routes: camelCase keys only, unknown keys rejected
    (so a forged ``ownerId`` or ``organizationId`` is a 422, F-32)."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=False)


class WebSort(StrEnum):
    UPDATED_DESC = "updatedAt:desc"
    UPDATED_ASC = "updatedAt:asc"


class PageInfo(CamelModel):
    next_cursor: str | None
    total: int | None = Field(ge=0)


class ResponseMeta(CamelModel):
    correlation_id: str
    as_of: datetime
    quality: Literal["complete", "partial", "stale"] = "complete"
    source: Literal["synthetic", "service"] = "service"


def response_meta() -> ResponseMeta:
    return ResponseMeta(
        correlation_id=get_request_id() or uuid.uuid4().hex,
        as_of=datetime.now(UTC),
    )


class WebPage[T](CamelModel):
    data: list[T]
    page: PageInfo
    meta: ResponseMeta

    @classmethod
    def build(cls, items: Sequence[Any], *, next_cursor: str | None, total: int) -> WebPage[T]:
        return cls(
            data=list(items),
            page=PageInfo(next_cursor=next_cursor, total=total),
            meta=response_meta(),
        )


class WebListParams:
    """FastAPI dependency for ``?cursor=&limit=&sort=``."""

    def __init__(
        self,
        cursor: str | None = Query(
            None, max_length=MAX_CURSOR_LENGTH, description="`page.nextCursor` from the last page."
        ),
        limit: int = Query(WEB_DEFAULT_LIMIT, ge=1, le=WEB_MAX_LIMIT, description="1-100."),
        sort: WebSort = Query(WebSort.UPDATED_DESC, description="Order by `updatedAt`."),
    ) -> None:
        self.cursor = cursor
        self.limit = limit
        self.sort = sort


WebList = Annotated[WebListParams, Depends()]


@dataclass(frozen=True)
class Cursor:
    updated_at: datetime
    id: uuid.UUID
    sort: WebSort


def encode_cursor(cursor: Cursor) -> str:
    raw = json.dumps(
        {"u": cursor.updated_at.isoformat(), "i": str(cursor.id), "s": cursor.sort.value},
        separators=(",", ":"),
    )
    return base64.urlsafe_b64encode(raw.encode()).decode().rstrip("=")


def _invalid_cursor() -> ValidationAppError:
    return ValidationAppError(
        "Invalid cursor.",
        code="INVALID_CURSOR",
        details=[{"field": "query.cursor", "message": "Use page.nextCursor unchanged."}],
    )


def decode_cursor(value: str, sort: WebSort) -> Cursor:
    try:
        padded = value + "=" * (-len(value) % 4)
        data = json.loads(base64.urlsafe_b64decode(padded.encode()))
        cursor = Cursor(
            updated_at=datetime.fromisoformat(data["u"]),
            id=uuid.UUID(data["i"]),
            sort=WebSort(data["s"]),
        )
    except (ValueError, KeyError, TypeError, binascii.Error, json.JSONDecodeError) as exc:
        raise _invalid_cursor() from exc
    if cursor.sort is not sort or cursor.updated_at.tzinfo is None:
        raise _invalid_cursor()
    return cursor


async def keyset_page[M](
    session: AsyncSession,
    stmt: Select[tuple[M]],
    *,
    updated_col: InstrumentedAttribute[datetime],
    id_col: InstrumentedAttribute[uuid.UUID],
    params: WebListParams,
    options: Sequence[Any] = (),
) -> tuple[list[M], str | None, int]:
    """Run ``stmt`` one page at a time; returns ``(rows, next_cursor, total)``."""
    total = await session.scalar(select(func.count()).select_from(stmt.order_by(None).subquery()))
    descending = params.sort is WebSort.UPDATED_DESC
    if params.cursor:
        cur = decode_cursor(params.cursor, params.sort)
        if descending:
            stmt = stmt.where(
                or_(
                    updated_col < cur.updated_at,
                    and_(updated_col == cur.updated_at, id_col < cur.id),
                )
            )
        else:
            stmt = stmt.where(
                or_(
                    updated_col > cur.updated_at,
                    and_(updated_col == cur.updated_at, id_col > cur.id),
                )
            )
    order = (updated_col.desc(), id_col.desc()) if descending else (updated_col.asc(), id_col.asc())
    rows = list(
        (await session.execute(stmt.options(*options).order_by(*order).limit(params.limit + 1)))
        .scalars()
        .all()
    )
    next_cursor = None
    if len(rows) > params.limit:
        rows = rows[: params.limit]
        last = rows[-1]
        next_cursor = encode_cursor(
            Cursor(
                updated_at=getattr(last, updated_col.key),
                id=getattr(last, id_col.key),
                sort=params.sort,
            )
        )
    return rows, next_cursor, int(total or 0)
