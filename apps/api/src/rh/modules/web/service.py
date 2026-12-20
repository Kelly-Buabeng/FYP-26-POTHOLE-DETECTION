"""Web view of reports: the same data and rules as ``rh.modules.reports.service``,
shaped for the web client (RW categories, stages, camelCase).

Visibility is the reports module's (owner, ``reports:read_all``, or
``reports:read_agency`` through an active membership), narrowed further by the
``X-Organization-Id`` scope when one is sent.
"""

from __future__ import annotations

import hashlib
import json
import uuid
from datetime import datetime
from typing import Any

from fastapi import Request
from sqlalchemy import Select, cast, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from rh.core.config import Settings
from rh.core.errors import ForbiddenError, ValidationAppError
from rh.core.web_contract import WebListParams, keyset_page
from rh.modules.agencies.models import Agency
from rh.modules.incidents import service as incidents_service
from rh.modules.incidents.models import Incident, IncidentLinkType
from rh.modules.reports import service as reports_service
from rh.modules.reports.geo import BoundingBox
from rh.modules.reports.lifecycle import STAGE_LABELS, ReportStage
from rh.modules.reports.models import (
    CategoryScheme,
    LocationSource,
    MatchDecision,
    Recurrence,
    Report,
    ReportCategory,
    ReportEvent,
    ReportSource,
    TrafficImpact,
)
from rh.modules.reports.taxonomy import DESCRIPTION_REQUIRED_CODES
from rh.modules.users.models import User
from rh.modules.users.rbac import PermissionCode
from rh.modules.web.schemas import (
    AgencyOut,
    IncidentListItem,
    IncidentOut,
    NearbyIncidentOut,
    PriorityOut,
    PublicIncidentOut,
    PublicLocationOut,
    ReportState,
    WebCategoryOut,
    WebLocationOut,
    WebReportCreate,
    WebReportEventOut,
    WebReportOut,
)

WEB_REPORT_LOAD_OPTIONS = (
    selectinload(Report.category).selectinload(ReportCategory.web_parent),
    selectinload(Report.web_category),
    selectinload(Report.media),
)

SEVERITY_LABELS = {
    "minor": "Minor",
    "low": "Low",
    "moderate": "Moderate",
    "high": "High",
    "critical": "Critical",
}
SEVERITY_BY_LABEL = {label: code for code, label in SEVERITY_LABELS.items()}


# ----------------------------------------------------------------------------- categories


async def list_web_categories(session: AsyncSession) -> list[WebCategoryOut]:
    rows = (
        await session.execute(
            select(ReportCategory)
            .where(
                ReportCategory.scheme == CategoryScheme.WEB.value,
                ReportCategory.is_active.is_(True),
            )
            .order_by(ReportCategory.sort_order, ReportCategory.code)
        )
    ).scalars()
    legacy = {
        c.id: c.code
        for c in (
            await session.execute(
                select(ReportCategory).where(ReportCategory.scheme == CategoryScheme.LEGACY.value)
            )
        ).scalars()
    }
    return [
        WebCategoryOut(
            id=row.code,
            title=row.name,
            group=row.description,
            requires_photo=row.requires_photo,
            expires_after_hours=row.expires_after_hours,
            legacy_code=legacy.get(row.legacy_id) if row.legacy_id else None,
        )
        for row in rows
    ]


async def get_web_category(session: AsyncSession, code: str) -> ReportCategory:
    category = await session.scalar(
        select(ReportCategory).where(
            ReportCategory.code == code.upper(),
            ReportCategory.scheme == CategoryScheme.WEB.value,
            ReportCategory.is_active.is_(True),
        )
    )
    if category is None or category.legacy_id is None:
        raise ValidationAppError(
            "Unknown or inactive category.",
            code="INVALID_CATEGORY",
            details=[{"field": "body.categoryId", "message": "Use RW01..RW22."}],
        )
    return category


# ----------------------------------------------------------------------------- serialising


def _web_category(report: Report) -> ReportCategory | None:
    return report.web_category or report.category.web_parent


def report_state(stage: ReportStage) -> ReportState:
    if stage is ReportStage.REPORTED:
        return "accepted"
    if stage is ReportStage.UNDER_VERIFICATION:
        return "under-review"
    if stage is ReportStage.REJECTED:
        return "rejected"
    return "approved"


async def serialize_web_reports(
    session: AsyncSession,
    reports: list[Report],
    *,
    staff_view: bool,
    incident_ids: dict[uuid.UUID, uuid.UUID] | None = None,
) -> list[WebReportOut]:
    """Web objects for reports loaded with :data:`WEB_REPORT_LOAD_OPTIONS`."""
    agency_ids = {r.assigned_agency_id for r in reports if r.assigned_agency_id}
    agencies: dict[uuid.UUID, Agency] = {}
    if agency_ids:
        agencies = {
            a.id: a
            for a in (await session.execute(select(Agency).where(Agency.id.in_(agency_ids))))
            .scalars()
            .all()
        }
    if incident_ids is None:
        incident_ids = await incidents_service.incident_ids_for(session, [r.id for r in reports])
    out: list[WebReportOut] = []
    for r in reports:
        category = _web_category(r)
        agency = agencies.get(r.assigned_agency_id) if r.assigned_agency_id else None
        out.append(
            WebReportOut(
                id=r.id,
                reference=r.reference,
                version=r.version,
                reporter_id=r.reporter_id,
                category_id=category.code if category else None,
                category_title=category.name if category else None,
                subtype_label=r.subtype_label,
                description=r.description,
                location=WebLocationOut(
                    latitude=float(r.latitude),
                    longitude=float(r.longitude),
                    accuracy_metres=(
                        float(r.location_accuracy_m) if r.location_accuracy_m is not None else None
                    ),
                    source=LocationSource(r.location_source) if r.location_source else None,
                ),
                location_description=r.location_description,
                road=r.road,
                landmark=r.landmark,
                region=r.reported_region,
                district=r.reported_district,
                recurrence=Recurrence(r.recurrence) if r.recurrence else None,
                traffic=TrafficImpact(r.traffic_impact) if r.traffic_impact else None,
                obstruction=r.obstruction,
                match_decision=MatchDecision(r.match_decision) if r.match_decision else None,
                observed_at=r.captured_at or r.submitted_at,
                accepted_at=r.submitted_at,
                updated_at=r.updated_at,
                resolved_at=r.resolved_at,
                state=report_state(r.stage),
                stage=STAGE_LABELS[r.stage],
                stage_code=r.stage.value,
                severity=SEVERITY_LABELS.get(r.severity) if r.severity else None,  # type: ignore[arg-type]
                priority=(
                    PriorityOut(
                        label=r.priority_label or r.priority.value.title(),
                        reason=r.priority_reason if staff_view else None,
                    )
                    if r.priority
                    else None
                ),
                incident_id=incident_ids.get(r.id),
                evidence_ids=[m.id for m in r.media],
                assigned_agency=(
                    AgencyOut(id=agency.id, code=agency.code, name=agency.name) if agency else None
                ),
                source=r.source.value,
            )
        )
    return out


async def load_web_report(session: AsyncSession, report_id: uuid.UUID) -> Report:
    report = await session.scalar(
        select(Report)
        .where(Report.id == report_id)
        .options(*WEB_REPORT_LOAD_OPTIONS)
        .execution_options(populate_existing=True)
    )
    if report is None:
        raise reports_service.report_not_found()
    return report


# ----------------------------------------------------------------------------- visibility


async def visible_report(
    session: AsyncSession,
    report_ref: str,
    user: User,
    organization: uuid.UUID | None,
) -> tuple[Report, bool]:
    """``(report, staff_view)`` for a report the caller may see on the web routes.

    Staff visibility additionally requires the report to belong to the
    ``X-Organization-Id`` agency when one is sent. Anything else is 404.
    """
    report, staff_view = await reports_service.get_visible_report(session, report_ref, user)
    if staff_view and organization is not None and report.assigned_agency_id != organization:
        staff_view = False
    if not staff_view and report.reporter_id != user.id:
        raise reports_service.report_not_found()
    return await load_web_report(session, report.id), staff_view


# ----------------------------------------------------------------------------- creation


def request_fingerprint(data: WebReportCreate) -> str:
    """SHA-256 of the request body minus the retry key: equal bodies, equal fingerprint."""
    payload = data.model_dump(mode="json", exclude={"client_request_id"})
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode()).hexdigest()


async def create_web_report(
    session: AsyncSession,
    *,
    user: User,
    data: WebReportCreate,
    client_request_id: str | None,
    settings: Settings,
    request: Request | None,
) -> tuple[WebReportOut, bool]:
    """Create a report from the web form; ``(report, created)``. Commits."""

    async def _build() -> reports_service.NewReport:
        web_category = await get_web_category(session, data.category_id)
        legacy = await session.get(ReportCategory, web_category.legacy_id)
        if legacy is None:  # pragma: no cover - FK guarantees it
            raise ValidationAppError("Category is not configured.", code="INVALID_CATEGORY")
        if web_category.code in DESCRIPTION_REQUIRED_CODES and not data.description:
            raise ValidationAppError(
                "Describe the unlisted issue for review.",
                code="DESCRIPTION_REQUIRED",
                details=[{"field": "body.description", "message": "Required for RW22."}],
            )
        if data.match_decision == "confirm" and data.match_incident_id is None:
            raise ValidationAppError(
                "Choose the incident you are confirming.",
                code="MATCH_REQUIRED",
                details=[{"field": "body.matchIncidentId", "message": "Required to confirm."}],
            )
        on_insert = None
        if data.match_decision == "confirm" and data.match_incident_id is not None:
            incident = await incidents_service.matchable_incident(
                session,
                data.match_incident_id,
                web_category,
                data.location.latitude,
                data.location.longitude,
            )

            async def _link(report: Report) -> None:
                await incidents_service.link_report(
                    session, incident, report, IncidentLinkType.CONFIRMED, user
                )

            on_insert = _link
        return reports_service.NewReport(
            category=legacy,
            subcategory=None,
            description=data.description,
            latitude=data.location.latitude,
            longitude=data.location.longitude,
            accuracy_m=data.location.accuracy_metres,
            location_description=data.location_description,
            captured_at=data.observed_at,
            media_ids=data.evidence_ids,
            client_request_id=client_request_id,
            observation={
                "road": data.road,
                "landmark": data.landmark,
                "reported_region": data.region,
                "reported_district": data.district,
                "recurrence": data.recurrence.value if data.recurrence else None,
                "traffic_impact": data.traffic.value if data.traffic else None,
                "obstruction": data.obstruction,
                "location_source": data.location.source.value if data.location.source else None,
                "match_decision": data.match_decision.value if data.match_decision else None,
            },
            web_category=web_category,
            subtype_label=data.subtype_label,
            photo_category=web_category,
            on_insert=on_insert,
        )

    report, created = await reports_service.create_report_record(
        session,
        user=user,
        client_request_id=client_request_id,
        build=_build,
        source=ReportSource.WEB,
        settings=settings,
        request=request,
        fingerprint=request_fingerprint(data),
    )
    report = await load_web_report(session, report.id)
    (out,) = await serialize_web_reports(session, [report], staff_view=False)
    return out, created


# ----------------------------------------------------------------------------- listing


def _category_filter(stmt: Select[tuple[Report]], rw: ReportCategory) -> Select[tuple[Report]]:
    legacy_with_parent = select(ReportCategory.id).where(ReportCategory.web_parent_id == rw.id)
    return stmt.where(
        or_(
            Report.web_category_id == rw.id,
            Report.web_category_id.is_(None) & Report.category_id.in_(legacy_with_parent),
        )
    )


async def list_web_reports(
    session: AsyncSession,
    *,
    user: User,
    params: WebListParams,
    mine: bool,
    organization: uuid.UUID | None,
    category_id: str | None = None,
    stage: ReportStage | None = None,
    bbox: BoundingBox | None = None,
    updated_from: datetime | None = None,
) -> tuple[list[WebReportOut], str | None, int]:
    stmt = select(Report)
    staff_view = not mine
    if mine:
        stmt = stmt.where(Report.reporter_id == user.id)
    else:
        if not reports_service.is_staff(user):
            raise ForbiddenError(
                "You do not have permission to list reports.", code="INSUFFICIENT_PERMISSIONS"
            )
        if organization is not None:
            stmt = stmt.where(Report.assigned_agency_id == organization)
        elif not user.has_permissions(PermissionCode.REPORTS_READ_ALL):
            agency_ids = await reports_service.active_agency_ids(session, user.id)
            stmt = stmt.where(Report.assigned_agency_id.in_(agency_ids or {uuid.uuid4()}))
    if category_id:
        stmt = _category_filter(stmt, await get_web_category(session, category_id))
    if stage is not None:
        stmt = stmt.where(Report.stage == stage)
    if updated_from is not None:
        stmt = stmt.where(Report.updated_at >= updated_from)
    if bbox is not None:
        from geoalchemy2 import Geography

        envelope = func.ST_MakeEnvelope(
            bbox.min_lng, bbox.min_lat, bbox.max_lng, bbox.max_lat, 4326
        )
        stmt = stmt.where(func.ST_Intersects(Report.location, cast(envelope, Geography(srid=4326))))
    rows, next_cursor, total = await keyset_page(
        session,
        stmt,
        updated_col=Report.updated_at,
        id_col=Report.id,
        params=params,
        options=WEB_REPORT_LOAD_OPTIONS,
    )
    return (
        await serialize_web_reports(session, rows, staff_view=staff_view),
        next_cursor,
        total,
    )


# ----------------------------------------------------------------------------- history


def event_out(event: ReportEvent, *, staff_view: bool) -> WebReportEventOut:
    return WebReportEventOut(
        id=event.id,
        action=event.action,
        from_stage=STAGE_LABELS[event.from_stage] if event.from_stage else None,
        to_stage=STAGE_LABELS[event.to_stage] if event.to_stage else None,
        note=event.note,
        version=event.version,
        at=event.created_at,
        actor_id=event.actor_id if staff_view else None,
        reason=(event.details or {}).get("reason") if staff_view else None,
    )


async def report_history(
    session: AsyncSession, report: Report, *, staff_view: bool
) -> list[WebReportEventOut]:
    stmt = select(ReportEvent).where(ReportEvent.report_id == report.id)
    if not staff_view:
        stmt = stmt.where(ReportEvent.public.is_(True))
    rows = (
        await session.execute(stmt.order_by(ReportEvent.created_at, ReportEvent.version))
    ).scalars()
    return [event_out(e, staff_view=staff_view) for e in rows]


def json_safe(details: dict[str, Any]) -> dict[str, Any]:
    return json.loads(json.dumps(details, default=str))


# ----------------------------------------------------------------------------- incidents


def _incident_severity(incident: Incident) -> Any:
    severity = incident.primary_report.severity
    return SEVERITY_LABELS.get(severity) if severity else None


def incident_item(incident: Incident) -> IncidentListItem:
    return IncidentListItem(
        id=incident.id,
        title=incident.title,
        category_id=incident.web_category.code,
        stage=STAGE_LABELS[incident.primary_report.stage],
        updated_at=incident.updated_at,
    )


def public_incident(incident: Incident) -> PublicIncidentOut:
    stage = incident.primary_report.stage
    return PublicIncidentOut(
        id=incident.id,
        title=incident.title,
        category_id=incident.web_category.code,
        category_title=incident.web_category.name,
        stage=STAGE_LABELS[stage],
        stage_code=stage.value,
        citizen_status=incidents_service.citizen_status(stage),
        severity=_incident_severity(incident),
        road=incident.road,
        area=incident.area,
        location=PublicLocationOut(
            latitude=incidents_service.public_coordinate(incident.latitude),
            longitude=incidents_service.public_coordinate(incident.longitude),
        ),
        report_count=len(incident.links),
        updated_at=incident.updated_at,
    )


def nearby_incident(incident: Incident, distance: float) -> NearbyIncidentOut:
    return NearbyIncidentOut(
        **public_incident(incident).model_dump(), distance_metres=round(distance, 1)
    )


def staff_incident(incident: Incident) -> IncidentOut:
    report = incident.primary_report
    return IncidentOut(
        id=incident.id,
        version=report.version,
        title=incident.title,
        category_id=incident.web_category.code,
        organization_id=report.assigned_agency_id,
        jurisdiction_id=None,
        stage=STAGE_LABELS[report.stage],
        severity=_incident_severity(incident),
        priority=(
            PriorityOut(
                label=report.priority_label or report.priority.value.title(),
                reason=report.priority_reason,
            )
            if report.priority
            else None
        ),
        location=WebLocationOut(
            latitude=float(incident.latitude),
            longitude=float(incident.longitude),
            accuracy_metres=None,
            source=None,
        ),
        report_ids=[link.report_id for link in incident.links],
        primary_report_id=incident.primary_report_id,
        asset_id=None,
        updated_at=incident.updated_at,
    )
