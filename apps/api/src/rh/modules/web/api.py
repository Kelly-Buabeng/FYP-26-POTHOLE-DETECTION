"""Web-facing routes under ``/api/v1/web`` (backend vs web audit, decision 1).

camelCase JSON, the cursor envelope of ``rh.core.web_contract``, RW categories and
web stages. Every rule (permissions, D-11 date window, 10-degree bbox, Ghana bounds,
upload checks, rate limits) is the one the existing routes enforce, through the same
services. Full list and error codes: ``docs/api/WEB.md``.
"""

from __future__ import annotations

import uuid
from collections.abc import Callable
from datetime import datetime
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Query, Request, Response
from fastapi import status as http_status

from rh.core.config import Settings, get_settings
from rh.core.db import SessionDep
from rh.core.errors import NotFoundError, ValidationAppError
from rh.core.idempotency import IdempotencyKeyHeader, resolve_idempotency_key
from rh.core.ratelimit import RateLimiterDep, enforce
from rh.core.schemas import ErrorResponse
from rh.core.web_contract import WebList, WebPage
from rh.modules.auth.dependencies import CurrentUser, require_permissions
from rh.modules.incidents import service as incidents_service
from rh.modules.reports import service as reports_service
from rh.modules.reports.geo import BoundingBox, parse_bbox
from rh.modules.reports.lifecycle import ReportStage
from rh.modules.reports.models import ReportCategory
from rh.modules.users.models import User
from rh.modules.users.rbac import PermissionCode
from rh.modules.web import actions, service
from rh.modules.web.deps import OrganizationScope
from rh.modules.web.schemas import (
    AssignCommand,
    IncidentListItem,
    IncidentOut,
    MergeCommand,
    NearbyIncidentOut,
    PriorityCommand,
    PublicIncidentOut,
    ReclassifyCommand,
    RequestEvidenceCommand,
    SeverityCommand,
    SeverityLabel,
    StaffCommand,
    StageChange,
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


# ----------------------------------------------------------------------------- staff actions

StaffUser = Annotated[User, Depends(require_permissions(PermissionCode.REPORTS_UPDATE_STATUS))]

ACTION_ERRORS: dict[int | str, dict[str, object]] = {
    **AUTH_ERRORS,
    403: _err(
        "`INSUFFICIENT_PERMISSIONS`, `ACCOUNT_DISABLED`, `ORGANIZATION_FORBIDDEN`, "
        "`SELF_REVIEW_FORBIDDEN` or `INDEPENDENT_REVIEW_REQUIRED`."
    ),
    404: _err("`REPORT_NOT_FOUND` (also when the report is outside your scope)."),
    409: _err(
        "`VERSION_CONFLICT` (stale `version`; nothing changed), `TRANSITION_NOT_APPROVED` "
        "or `IDEMPOTENCY_CONFLICT`."
    ),
    422: _err(
        "`VALIDATION_ERROR`, `IDEMPOTENCY_KEY_MISMATCH`, `INVALID_STAGE`, `INVALID_CATEGORY`, "
        "`INVALID_ASSIGNMENT` or `MERGE_TARGET_INVALID`."
    ),
}


async def _act(
    action: str,
    report_ref: str,
    cmd: StaffCommand,
    *,
    user: User,
    session: SessionDep,
    organization: uuid.UUID | None,
    request: Request,
    idempotency_key: str | None,
) -> WebReportOut:
    key = resolve_idempotency_key(idempotency_key, cmd.key)
    out, _applied = await actions.run_action(
        session,
        action=action,
        report_ref=report_ref,
        user=user,
        organization=organization,
        cmd=cmd,
        key=key,
        request=request,
    )
    return out


def _action_route(path: str, summary: str) -> Callable[[Any], Any]:
    return router.post(
        f"/reports/{{report_ref}}/actions/{path}",
        response_model=WebReportOut,
        summary=summary,
        responses=ACTION_ERRORS,
    )


@_action_route("stage", "Change stage (web staff)")
async def change_stage(
    report_ref: str,
    cmd: StageChange,
    request: Request,
    user: StaffUser,
    session: SessionDep,
    organization: OrganizationScope,
    idempotency_key: IdempotencyKeyHeader = None,
) -> WebReportOut:
    """Moves the report along the approved rows of the web lifecycle (see WEB.md).
    `Verified`, `Rejected`, `Duplicate`, `Prioritized` and `Assigned` have their own
    actions. Resuming from a pause needs `reports:assign`."""
    return await _act(
        "stage",
        report_ref,
        cmd,
        user=user,
        session=session,
        organization=organization,
        request=request,
        idempotency_key=idempotency_key,
    )


@_action_route("verify", "Verify a report (web staff)")
async def verify(
    report_ref: str,
    cmd: StaffCommand,
    request: Request,
    user: StaffUser,
    session: SessionDep,
    organization: OrganizationScope,
    idempotency_key: IdempotencyKeyHeader = None,
) -> WebReportOut:
    """`Under verification` -> `Verified`. Not on your own report."""
    return await _act(
        "verify",
        report_ref,
        cmd,
        user=user,
        session=session,
        organization=organization,
        request=request,
        idempotency_key=idempotency_key,
    )


@_action_route("reject", "Reject a report (web staff)")
async def reject(
    report_ref: str,
    cmd: StaffCommand,
    request: Request,
    user: StaffUser,
    session: SessionDep,
    organization: OrganizationScope,
    idempotency_key: IdempotencyKeyHeader = None,
) -> WebReportOut:
    """`Under verification` -> `Rejected`. The reason stays staff-only."""
    return await _act(
        "reject",
        report_ref,
        cmd,
        user=user,
        session=session,
        organization=organization,
        request=request,
        idempotency_key=idempotency_key,
    )


@_action_route("reclassify", "Reclassify a report (web staff)")
async def reclassify(
    report_ref: str,
    cmd: ReclassifyCommand,
    request: Request,
    user: StaffUser,
    session: SessionDep,
    organization: OrganizationScope,
    idempotency_key: IdempotencyKeyHeader = None,
) -> WebReportOut:
    """Change the RW category during intake or right after verification."""
    return await _act(
        "reclassify",
        report_ref,
        cmd,
        user=user,
        session=session,
        organization=organization,
        request=request,
        idempotency_key=idempotency_key,
    )


@_action_route("merge", "Merge a duplicate report (web staff)")
async def merge(
    report_ref: str,
    cmd: MergeCommand,
    request: Request,
    user: StaffUser,
    session: SessionDep,
    organization: OrganizationScope,
    idempotency_key: IdempotencyKeyHeader = None,
) -> WebReportOut:
    """Marks this report `Duplicate` of another open report. Both keep their ids,
    references and history. Merge reversal is not approved yet."""
    return await _act(
        "merge",
        report_ref,
        cmd,
        user=user,
        session=session,
        organization=organization,
        request=request,
        idempotency_key=idempotency_key,
    )


@_action_route("request-evidence", "Request more information (web staff)")
async def request_evidence(
    report_ref: str,
    cmd: RequestEvidenceCommand,
    request: Request,
    user: StaffUser,
    session: SessionDep,
    organization: OrganizationScope,
    idempotency_key: IdempotencyKeyHeader = None,
) -> WebReportOut:
    """Adds `messageToReporter` to the reporter's history. No stage change."""
    return await _act(
        "request-evidence",
        report_ref,
        cmd,
        user=user,
        session=session,
        organization=organization,
        request=request,
        idempotency_key=idempotency_key,
    )


@_action_route("severity", "Set severity (web staff)")
async def set_severity(
    report_ref: str,
    cmd: SeverityCommand,
    request: Request,
    user: StaffUser,
    session: SessionDep,
    organization: OrganizationScope,
    idempotency_key: IdempotencyKeyHeader = None,
) -> WebReportOut:
    """Severity is separate from priority. Verified, open reports only."""
    return await _act(
        "severity",
        report_ref,
        cmd,
        user=user,
        session=session,
        organization=organization,
        request=request,
        idempotency_key=idempotency_key,
    )


@_action_route("priority", "Set priority (web staff)")
async def set_priority(
    report_ref: str,
    cmd: PriorityCommand,
    request: Request,
    user: StaffUser,
    session: SessionDep,
    organization: OrganizationScope,
    idempotency_key: IdempotencyKeyHeader = None,
) -> WebReportOut:
    """`Assessment scheduled` -> `Prioritized` when set there. Changing an existing
    priority is an override and needs `reports:assign`."""
    return await _act(
        "priority",
        report_ref,
        cmd,
        user=user,
        session=session,
        organization=organization,
        request=request,
        idempotency_key=idempotency_key,
    )


@_action_route("assign", "Assign or hand over (web staff)")
async def assign(
    report_ref: str,
    cmd: AssignCommand,
    request: Request,
    user: StaffUser,
    session: SessionDep,
    organization: OrganizationScope,
    idempotency_key: IdempotencyKeyHeader = None,
) -> WebReportOut:
    """Needs `reports:assign`. `Prioritized` -> `Assigned`; later stages keep their stage
    (hand over). Only administrators can assign outside their own agency."""
    return await _act(
        "assign",
        report_ref,
        cmd,
        user=user,
        session=session,
        organization=organization,
        request=request,
        idempotency_key=idempotency_key,
    )


# ----------------------------------------------------------------------------- incidents

SeverityQuery = Annotated[
    SeverityLabel | None, Query(description="`Minor`, `Low`, `Moderate`, `High`, `Critical`.")
]
NOT_FOUND: dict[int | str, dict[str, object]] = {404: _err("`INCIDENT_NOT_FOUND`.")}


def incident_not_found() -> NotFoundError:
    return NotFoundError("Incident not found.", code="INCIDENT_NOT_FOUND")


async def _rw(session: SessionDep, code: str | None) -> ReportCategory | None:
    return await service.get_web_category(session, code) if code else None


@router.get(
    "/incidents",
    response_model=WebPage[IncidentListItem],
    summary="Incident list (web)",
    responses=LIST_ERRORS,
)
async def list_incidents(
    params: WebList,
    user: CurrentUser,
    session: SessionDep,
    organization: OrganizationScope,
    category_id: CategoryQuery = None,
) -> WebPage[IncidentListItem]:
    """The web's incident list contract: `id`, `title`, `categoryId`, `stage`,
    `updatedAt` only. Staff get the incidents in their scope (narrowed by
    `X-Organization-Id`); everyone else gets the public list."""
    rows, next_cursor, total = await incidents_service.list_incidents(
        session,
        params=params,
        staff=reports_service.is_staff(user),
        user=user,
        organization=organization,
        rw=await _rw(session, category_id),
    )
    return WebPage[IncidentListItem].build(
        [service.incident_item(i) for i in rows], next_cursor=next_cursor, total=total
    )


@router.get(
    "/incidents/nearby",
    response_model=list[NearbyIncidentOut],
    summary="Possible matches near here (web)",
    responses={**AUTH_ERRORS, 422: _err("`VALIDATION_ERROR` or `INVALID_CATEGORY`.")},
)
async def nearby_incidents(
    user: ReporterUser,
    session: SessionDep,
    latitude: Annotated[float, Query(ge=-90, le=90)],
    longitude: Annotated[float, Query(ge=-180, le=180)],
    category_id: Annotated[str, Query(alias="categoryId", min_length=4, max_length=4)],
) -> list[NearbyIncidentOut]:
    """Open incidents of the same RW category within the category's `dedup_radius_m`
    (default 100 m), nearest first, at most 5. Citizen-safe: no reporter data, no
    photos. Use an item's `id` as `matchIncidentId` with `matchDecision: "confirm"`."""
    rw = await service.get_web_category(session, category_id)
    found = await incidents_service.nearby(session, rw, latitude, longitude)
    return [service.nearby_incident(incident, distance) for incident, distance in found]


@router.get(
    "/incidents/{incident_id}",
    response_model=IncidentOut,
    summary="Incident detail for staff (web)",
    responses={**AUTH_ERRORS, **NOT_FOUND},
)
async def staff_incident(
    incident_id: uuid.UUID, user: CurrentUser, session: SessionDep, organization: OrganizationScope
) -> IncidentOut:
    """Staff view (the web's `incidentSchema`). Outside your scope: 404. Citizens use
    `GET /web/public/incidents/{id}`."""
    incident = await incidents_service.get_incident(session, incident_id)
    if (
        incident is None
        or not reports_service.is_staff(user)
        or not await incidents_service.staff_can_see(session, incident, user, organization)
    ):
        raise incident_not_found()
    return service.staff_incident(incident)


@router.get(
    "/public/incidents",
    response_model=WebPage[PublicIncidentOut],
    summary="Citizen incident map and list (web)",
    responses=LIST_ERRORS,
)
async def public_incidents(
    params: WebList,
    user: CurrentUser,
    session: SessionDep,
    bbox: BBox,
    category_id: CategoryQuery = None,
    stage: StageQuery = None,
    severity: SeverityQuery = None,
    area: Annotated[str | None, Query(max_length=100)] = None,
    q: Annotated[str | None, Query(max_length=100, description="Title or road.")] = None,
) -> WebPage[PublicIncidentOut]:
    """For any signed-in user. Filters: `bbox` (sides <= 10 degrees), `categoryId`,
    `stage`, `severity`, `area`, `q`. No reporter data, no photos or media URLs;
    coordinates rounded to about 11 m."""
    rows, next_cursor, total = await incidents_service.list_incidents(
        session,
        params=params,
        staff=False,
        user=user,
        organization=None,
        rw=await _rw(session, category_id),
        stage=stage,
        severity=service.SEVERITY_BY_LABEL[severity] if severity else None,
        area=area,
        search=q,
        bbox=bbox,
    )
    return WebPage[PublicIncidentOut].build(
        [service.public_incident(i) for i in rows], next_cursor=next_cursor, total=total
    )


@router.get(
    "/public/incidents/{incident_id}",
    response_model=PublicIncidentOut,
    summary="Citizen incident detail (web)",
    responses={**AUTH_ERRORS, **NOT_FOUND},
)
async def public_incident(
    incident_id: uuid.UUID, user: CurrentUser, session: SessionDep
) -> PublicIncidentOut:
    incident = await incidents_service.get_incident(session, incident_id)
    if incident is None:
        raise incident_not_found()
    return service.public_incident(incident)
