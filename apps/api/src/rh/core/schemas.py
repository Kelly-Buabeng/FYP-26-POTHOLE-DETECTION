"""Shared Pydantic base classes and response envelopes.

Conventions (see ``apps/api/README.md`` / ``docs/api/CONVENTIONS.md``):

* JSON field names are **snake_case** - identical to the Python attribute names.
* Response schemas subclass :class:`APIModel` (``from_attributes=True`` so they
  can be built straight from ORM objects with ``Model.model_validate(orm_obj)``).
* Request-body schemas subclass :class:`RequestModel` (``extra="forbid"`` so
  unknown fields are rejected, whitespace is stripped). Give every string an
  explicit ``max_length``.
* List endpoints return :class:`Page` and take :class:`PaginationParams`::

      @router.get("", response_model=Page[ReportOut])
      async def list_reports(pagination: Pagination, session: SessionDep):
          items, total = await service.list_reports(
              session, offset=pagination.offset, limit=pagination.limit
          )
          return Page[ReportOut].create(items, total=total, params=pagination)
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Annotated, Any

from fastapi import Depends, Query
from pydantic import BaseModel, ConfigDict, Field

DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100


class APIModel(BaseModel):
    """Base for all API schemas (responses and shared nested objects)."""

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class RequestModel(APIModel):
    """Base for request bodies: unknown fields are rejected, strings are stripped."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Page[T](APIModel):
    """Standard envelope for paginated list responses."""

    items: list[T]
    total: int = Field(ge=0, description="Total number of items matching the query.")
    page: int = Field(ge=1, description="1-based page number.")
    page_size: int = Field(ge=1, le=MAX_PAGE_SIZE, description="Items per page.")

    @classmethod
    def create(cls, items: Sequence[Any], *, total: int, params: PaginationParams) -> Page[T]:
        return cls(items=list(items), total=total, page=params.page, page_size=params.page_size)


class PaginationParams:
    """FastAPI dependency parsing ``?page=&page_size=`` query parameters."""

    def __init__(
        self,
        page: int = Query(1, ge=1, description="1-based page number."),
        page_size: int = Query(
            DEFAULT_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE, description="Items per page (max 100)."
        ),
    ) -> None:
        self.page = page
        self.page_size = page_size

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size

    @property
    def limit(self) -> int:
        return self.page_size


Pagination = Annotated[PaginationParams, Depends()]
"""Type alias to use in route signatures: ``pagination: Pagination``."""


# ----------------------------------------------------------------------------- errors


class ErrorDetail(APIModel):
    """One problem inside an error (e.g. one invalid field)."""

    field: str | None = Field(
        default=None, description="Dotted location, e.g. `body.title` or `query.page`."
    )
    message: str
    type: str | None = Field(default=None, description="Machine-readable sub-code.")


class ErrorBody(APIModel):
    code: str = Field(description="Stable UPPER_SNAKE_CASE error code, e.g. `NOT_FOUND`.")
    message: str = Field(description="Human-readable message (safe to show users).")
    details: list[ErrorDetail] | None = None
    request_id: str | None = Field(
        default=None, description="Echo of the `X-Request-ID` header; quote it in bug reports."
    )


class ErrorResponse(APIModel):
    """The single error envelope returned by every failing endpoint."""

    error: ErrorBody


def _error_response(description: str) -> dict[str, Any]:
    return {"model": ErrorResponse, "description": description}


#: Responses every v1 route can return; attached at router level for OpenAPI docs.
COMMON_ERROR_RESPONSES: dict[int | str, dict[str, Any]] = {
    422: _error_response("Validation error (`VALIDATION_ERROR`)."),
    500: _error_response("Unexpected server error (`INTERNAL_ERROR`)."),
}
