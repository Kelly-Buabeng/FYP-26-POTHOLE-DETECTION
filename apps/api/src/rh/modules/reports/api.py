"""Report and report-category endpoints.

* ``GET  /api/v1/report-categories``            - public category tree (category picker).
* ``POST /api/v1/reports``                      - submit a report (``reports:create``).
* ``GET  /api/v1/reports/me``                   - the caller's reports.
* ``GET  /api/v1/reports``                      - staff list (agency-scoped or all).
* ``GET  /api/v1/reports/{report_ref}``         - one report by UUID or reference.
* ``GET  /api/v1/reports/{report_ref}/history`` - its status history.

Error codes: ``INVALID_CATEGORY``, ``INVALID_SUBCATEGORY``, ``LOCATION_OUTSIDE_GHANA``,
``INVALID_MEDIA``, ``PHOTO_REQUIRED``, ``INVALID_BBOX`` (422), ``REPORT_NOT_FOUND``
(404), plus the auth errors. Full contract: ``docs/api/REPORTS.md``.
"""

from __future__ import annotations

from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Header, Query, Request, Response
from fastapi import status as http_status

from rh.core.config import Settings, get_settings
from rh.core.db import SessionDep
from rh.core.errors import ValidationAppError
from rh.core.idempotency import IdempotencyKeyHeader, resolve_idempotency_key
from rh.core.ratelimit import RateLimiterDep, enforce
from rh.core.schemas import ErrorResponse, Page, Pagination
from rh.modules.auth.dependencies import CurrentUser, require_permissions
from rh.modules.media.storage import StorageDep
from rh.modules.reports import service
from rh.modules.reports.geo import parse_bbox
from rh.modules.reports.models import ReportPriority, ReportStatus
from rh.modules.reports.schemas import CategoryTreeOut, ReportCreate, ReportOut, StatusHistoryOut
from rh.modules.users.models import User
from rh.modules.users.rbac import PermissionCode

router = APIRouter(prefix="/reports", tags=["reports"])
categories_router = APIRouter(prefix="/report-categories", tags=["report-categories"])

SettingsDep = Annotated[Settings, Depends(get_settings)]
ReporterUser = Annotated[User, Depends(require_permissions(PermissionCode.REPORTS_CREATE))]
OwnReportsUser = Annotated[User, Depends(require_permissions(PermissionCode.REPORTS_READ_OWN))]


def _err(description: str) -> dict[str, object]:
    return {"model": ErrorResponse, "description": description}


_AUTH_ERRORS: dict[int | str, dict[str, object]] = {
    401: _err("`NOT_AUTHENTICATED`, `INVALID_TOKEN` or `TOKEN_EXPIRED`."),
    403: _err("`INSUFFICIENT_PERMISSIONS` or `ACCOUNT_DISABLED`."),
}


@categories_router.get("", response_model=list[CategoryTreeOut], summary="List report categories")
async def list_categories(session: SessionDep) -> list[CategoryTreeOut]:
    """Active hazard categories, each with its active `subcategories`, ordered for display.

    Public (no token needed). Not paginated: this is small reference data.
    """
    return await service.list_category_tree(session)


@router.post(
    "",
    response_model=ReportOut,
    status_code=http_status.HTTP_201_CREATED,
    summary="Submit a report",
    responses={
        200: {"model": ReportOut, "description": "Idempotent retry: the existing report."},
        **_AUTH_ERRORS,
        422: _err(
            "`VALIDATION_ERROR`, `INVALID_CATEGORY`, `INVALID_SUBCATEGORY`, "
            "`LOCATION_OUTSIDE_GHANA`, `INVALID_MEDIA`, `PHOTO_REQUIRED`, "
            "`IDEMPOTENCY_KEY_MISMATCH`."
        ),
        429: _err("`RATE_LIMITED` (`RATE_LIMIT_REPORTS_USER`) - see `Retry-After`."),
    },
)
async def create_report(
    data: ReportCreate,
    request: Request,
    response: Response,
    user: ReporterUser,
    session: SessionDep,
    storage: StorageDep,
    settings: SettingsDep,
    limiter: RateLimiterDep,
    x_client_platform: Annotated[
        str | None,
        Header(description="`mobile` or `web`; anything else is recorded as `api`."),
    ] = None,
    idempotency_key: IdempotencyKeyHeader = None,
) -> ReportOut:
    """Creates a report with status `submitted` and returns it (201).

    Sending the same `client_request_id` (or `Idempotency-Key` header) again returns the
    original report with 200.
    Limited to `RATE_LIMIT_REPORTS_USER` submissions per user (PLAN.md §8).
    """
    key = resolve_idempotency_key(idempotency_key, data.client_request_id)
    if key != data.client_request_id:
        data = data.model_copy(update={"client_request_id": key})
    await enforce(limiter, "reports:user", str(user.id), settings.rate_limit_reports_user)
    report, created = await service.create_report(
        session,
        user=user,
        data=data,
        source=service.source_from_header(x_client_platform),
        storage=storage,
        settings=settings,
        request=request,
    )
    if not created:
        response.status_code = http_status.HTTP_200_OK
    return report


@router.get(
    "/me", response_model=Page[ReportOut], summary="List my reports", responses=_AUTH_ERRORS
)
async def list_my_reports(
    pagination: Pagination,
    user: OwnReportsUser,
    session: SessionDep,
    storage: StorageDep,
    settings: SettingsDep,
    status: Annotated[ReportStatus | None, Query(description="Filter by status.")] = None,
) -> Page[ReportOut]:
    """The caller's own reports, newest first."""
    items, total = await service.list_my_reports(
        session,
        user,
        status=status,
        offset=pagination.offset,
        limit=pagination.limit,
        storage=storage,
        settings=settings,
    )
    return Page[ReportOut].create(items, total=total, params=pagination)


@router.get(
    "",
    response_model=Page[ReportOut],
    summary="List reports (staff)",
    responses={**_AUTH_ERRORS, 422: _err("`VALIDATION_ERROR` or `INVALID_BBOX`.")},
)
async def list_reports(
    pagination: Pagination,
    user: CurrentUser,
    session: SessionDep,
    storage: StorageDep,
    settings: SettingsDep,
    status: Annotated[ReportStatus | None, Query()] = None,
    category: Annotated[
        str | None,
        Query(max_length=64, description="Category or subcategory code, e.g. `pothole`."),
    ] = None,
    priority: Annotated[ReportPriority | None, Query()] = None,
    submitted_from: Annotated[datetime | None, Query(description="Inclusive, ISO-8601.")] = None,
    submitted_to: Annotated[datetime | None, Query(description="Inclusive, ISO-8601.")] = None,
    bbox: Annotated[
        str | None,
        Query(
            max_length=200,
            description="`min_lng,min_lat,max_lng,max_lat` (WGS84), e.g. `-0.21,5.64,-0.18,5.66`.",
        ),
    ] = None,
) -> Page[ReportOut]:
    """Requires `reports:read_all` (every report) or `reports:read_agency` (reports
    assigned to the caller's agencies). Newest first."""
    box = None
    if bbox is not None:
        try:
            box = parse_bbox(bbox)
        except ValueError as exc:
            raise ValidationAppError(
                "Invalid bbox.",
                code="INVALID_BBOX",
                details=[{"field": "query.bbox", "message": str(exc)}],
            ) from exc
    items, total = await service.list_reports_for_staff(
        session,
        user,
        status=status,
        category=category,
        priority=priority,
        submitted_from=submitted_from,
        submitted_to=submitted_to,
        bbox=box,
        offset=pagination.offset,
        limit=pagination.limit,
        storage=storage,
        settings=settings,
    )
    return Page[ReportOut].create(items, total=total, params=pagination)


@router.get(
    "/{report_ref}",
    response_model=ReportOut,
    summary="Get a report",
    responses={401: _AUTH_ERRORS[401], 404: _err("`REPORT_NOT_FOUND`.")},
)
async def get_report(
    report_ref: str,
    user: CurrentUser,
    session: SessionDep,
    storage: StorageDep,
    settings: SettingsDep,
) -> ReportOut:
    """`report_ref` is the report UUID or its reference (`RW-2026-000123`)."""
    return await service.get_report(session, report_ref, user, storage=storage, settings=settings)


@router.get(
    "/{report_ref}/history",
    response_model=list[StatusHistoryOut],
    summary="Get a report's status history",
    responses={401: _AUTH_ERRORS[401], 404: _err("`REPORT_NOT_FOUND`.")},
)
async def get_report_history(
    report_ref: str, user: CurrentUser, session: SessionDep
) -> list[StatusHistoryOut]:
    """Status transitions, oldest first. Not paginated (a report has few transitions)."""
    return await service.get_report_history(session, report_ref, user)
