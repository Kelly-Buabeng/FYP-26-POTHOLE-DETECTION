"""Web-facing routes under ``/api/v1/web`` (backend vs web audit, decision 1).

camelCase JSON, the cursor envelope of ``rh.core.web_contract``, RW categories and
web stages. Every rule (permissions, D-11 date window, 10-degree bbox, Ghana bounds,
upload checks, rate limits) is the one the existing routes enforce, through the same
services. Full list and error codes: ``docs/api/WEB.md``.
"""

from __future__ import annotations

from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request, Response
from fastapi import status as http_status

from rh.core.config import Settings, get_settings
from rh.core.db import SessionDep
from rh.core.errors import ValidationAppError
from rh.core.idempotency import IdempotencyKeyHeader, resolve_idempotency_key
from rh.core.ratelimit import RateLimiterDep, enforce
from rh.core.schemas import ErrorResponse
from rh.core.web_contract import WebList, WebPage
from rh.modules.auth.dependencies import CurrentUser, require_permissions
from rh.modules.reports.geo import BoundingBox, parse_bbox
from rh.modules.reports.lifecycle import ReportStage
from rh.modules.users.models import User
from rh.modules.users.rbac import PermissionCode
from rh.modules.web import service
from rh.modules.web.deps import OrganizationScope
from rh.modules.web.schemas import (
    WebCategoryOut,
    WebReportCreate,
    WebReportEventOut,
    WebReportOut,
)

router = APIRouter(prefix="/web", tags=["web"])

SettingsDep = Annotated[Settings, Depends(get_settings)]
ReporterUser = Annotated[User, Depends(require_permissions(PermissionCode.REPORTS_CREATE))]
OwnReportsUser = Annotated[User, Depends(require_permissions(PermissionCode.REPORTS_READ_OWN))]


def _err(description: str) -> dict[str, object]:
    return {"model": ErrorResponse, "description": description}


AUTH_ERRORS: dict[int | str, dict[str, object]] = {
    401: _err("`NOT_AUTHENTICATED`, `INVALID_TOKEN`, `TOKEN_EXPIRED` or `MFA_REQUIRED`."),
    403: _err("`INSUFFICIENT_PERMISSIONS`, `ACCOUNT_DISABLED` or `ORGANIZATION_FORBIDDEN`."),
}
LIST_ERRORS: dict[int | str, dict[str, object]] = {
    **AUTH_ERRORS,
    422: _err("`VALIDATION_ERROR`, `INVALID_CURSOR`, `INVALID_CATEGORY` or `INVALID_BBOX`."),
}


def bbox_query(
    bbox: Annotated[
        str | None,
        Query(max_length=200, description="`minLng,minLat,maxLng,maxLat`; sides <= 10 degrees."),
    ] = None,
) -> BoundingBox | None:
    if bbox is None:
        return None
    try:
        return parse_bbox(bbox)
    except ValueError as exc:
        raise ValidationAppError(
            "Invalid bbox.",
            code="INVALID_BBOX",
            details=[{"field": "query.bbox", "message": str(exc)}],
        ) from exc


BBox = Annotated[BoundingBox | None, Depends(bbox_query)]
CategoryQuery = Annotated[
    str | None, Query(alias="categoryId", max_length=8, description="`RW01`..`RW22`.")
]
StageQuery = Annotated[
    ReportStage | None, Query(description="Stage code, e.g. `under_verification`.")
]


# ----------------------------------------------------------------------------- categories


@router.get("/categories", response_model=list[WebCategoryOut], summary="Web report categories")
async def list_categories(session: SessionDep) -> list[WebCategoryOut]:
    """The web taxonomy RW01..RW22 (public, like `/report-categories`). Subtypes are free
    text on the web, so none are listed."""
    return await service.list_web_categories(session)


# ----------------------------------------------------------------------------- reports


@router.post(
    "/reports",
    response_model=WebReportOut,
    status_code=http_status.HTTP_201_CREATED,
    summary="Submit a report (web)",
    responses={
        200: {"model": WebReportOut, "description": "Retry with the same key and body."},
        **AUTH_ERRORS,
        409: _err("`IDEMPOTENCY_CONFLICT`: same key, different body."),
        422: _err(
            "`VALIDATION_ERROR`, `INVALID_CATEGORY`, `DESCRIPTION_REQUIRED`, `MATCH_REQUIRED`, "
            "`LOCATION_OUTSIDE_GHANA`, `INVALID_MEDIA`, `PHOTO_REQUIRED`, "
            "`IDEMPOTENCY_KEY_MISMATCH`, `INCIDENT_NOT_FOUND`."
        ),
        429: _err("`RATE_LIMITED` (shared with `POST /reports`), see `Retry-After`."),
    },
)
async def create_report(
    data: WebReportCreate,
    request: Request,
    response: Response,
    user: ReporterUser,
    session: SessionDep,
    settings: SettingsDep,
    limiter: RateLimiterDep,
    idempotency_key: IdempotencyKeyHeader = None,
) -> WebReportOut:
    """Creates a report at stage `Reported` (201). The retry key comes from the
    `Idempotency-Key` header or `clientRequestId`. The same key with the same body
    returns the original report (200); with a different body, 409."""
    key = resolve_idempotency_key(idempotency_key, data.client_request_id)
    await enforce(limiter, "reports:user", str(user.id), settings.rate_limit_reports_user)
    report, created = await service.create_web_report(
        session,
        user=user,
        data=data,
        client_request_id=key,
        settings=settings,
        request=request,
    )
    if not created:
        response.status_code = http_status.HTTP_200_OK
    return report


@router.get(
    "/reports/mine",
    response_model=WebPage[WebReportOut],
    summary="My reports (web)",
    responses=LIST_ERRORS,
)
async def my_reports(
    params: WebList,
    user: OwnReportsUser,
    session: SessionDep,
    category_id: CategoryQuery = None,
    stage: StageQuery = None,
) -> WebPage[WebReportOut]:
    items, next_cursor, total = await service.list_web_reports(
        session,
        user=user,
        params=params,
        mine=True,
        organization=None,
        category_id=category_id,
        stage=stage,
    )
    return WebPage[WebReportOut].build(items, next_cursor=next_cursor, total=total)


@router.get(
    "/reports",
    response_model=WebPage[WebReportOut],
    summary="Reports for staff (web)",
    responses=LIST_ERRORS,
)
async def staff_reports(
    params: WebList,
    user: CurrentUser,
    session: SessionDep,
    organization: OrganizationScope,
    bbox: BBox,
    category_id: CategoryQuery = None,
    stage: StageQuery = None,
    updated_from: Annotated[datetime | None, Query(alias="updatedFrom")] = None,
) -> WebPage[WebReportOut]:
    """`reports:read_all` (every report) or `reports:read_agency` (assigned to your
    agencies). With `X-Organization-Id`, only that agency's reports."""
    items, next_cursor, total = await service.list_web_reports(
        session,
        user=user,
        params=params,
        mine=False,
        organization=organization,
        category_id=category_id,
        stage=stage,
        bbox=bbox,
        updated_from=updated_from,
    )
    return WebPage[WebReportOut].build(items, next_cursor=next_cursor, total=total)


@router.get(
    "/reports/{report_ref}",
    response_model=WebReportOut,
    summary="Get a report (web)",
    responses={**AUTH_ERRORS, 404: _err("`REPORT_NOT_FOUND`.")},
)
async def get_report(
    report_ref: str, user: CurrentUser, session: SessionDep, organization: OrganizationScope
) -> WebReportOut:
    report, staff_view = await service.visible_report(session, report_ref, user, organization)
    (out,) = await service.serialize_web_reports(session, [report], staff_view=staff_view)
    return out


@router.get(
    "/reports/{report_ref}/history",
    response_model=list[WebReportEventOut],
    summary="A report's stage history (web)",
    responses={**AUTH_ERRORS, 404: _err("`REPORT_NOT_FOUND`.")},
)
async def get_report_history(
    report_ref: str, user: CurrentUser, session: SessionDep, organization: OrganizationScope
) -> list[WebReportEventOut]:
    """Oldest first. Reporters see citizen-safe events only; staff see all of them."""
    report, staff_view = await service.visible_report(session, report_ref, user, organization)
    return await service.report_history(session, report, staff_view=staff_view)
