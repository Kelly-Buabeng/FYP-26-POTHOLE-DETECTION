"""Incidents: creation, linking, matching and reads (backend vs web audit F-04, F-21).

Privacy (D-03/D-16): face and plate blurring does not exist yet, so nothing a citizen
can read about an incident carries reporter data, photos or media URLs. Public
coordinates are rounded to 4 decimals (about 11 m).
"""

from __future__ import annotations

import uuid
from collections.abc import Sequence
from datetime import UTC, datetime
from decimal import Decimal
from typing import Any

from geoalchemy2 import Geography
from sqlalchemy import Select, cast, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from rh.core.errors import ValidationAppError
from rh.core.web_contract import WebListParams, keyset_page
from rh.modules.incidents.models import Incident, IncidentLinkType, IncidentReport
from rh.modules.reports import service as reports_service
from rh.modules.reports.geo import BoundingBox
from rh.modules.reports.lifecycle import CITIZEN_STAGE_TEXT, STAGE_LABELS, ReportStage
from rh.modules.reports.models import Report, ReportCategory
from rh.modules.users.models import User
from rh.modules.users.rbac import PermissionCode

#: Matching radius when neither the RW category nor its legacy category sets one.
DEFAULT_MATCH_RADIUS_M = 100
#: Most "possible matches" returned at once.
MAX_NEARBY = 5
#: Stages in which an incident can still gain reports (the web's suggestion filter
#: drops Closed and Resolution verified; terminal stages are excluded too).
MATCHABLE_EXCLUDED = frozenset(
    {
        ReportStage.CLOSED,
        ReportStage.RESOLUTION_VERIFIED,
        ReportStage.REJECTED,
        ReportStage.DUPLICATE,
        ReportStage.EXPIRED,
    }
)
PUBLIC_DECIMALS = Decimal("0.0001")

INCIDENT_LOAD_OPTIONS = (
    selectinload(Incident.web_category),
    selectinload(Incident.primary_report),
    selectinload(Incident.links),
)


def incident_not_found() -> ValidationAppError:
    return ValidationAppError(
        "That incident is not open for matching.",
        code="INCIDENT_NOT_FOUND",
        details=[{"field": "body.matchIncidentId", "message": "unknown or closed incident"}],
    )


def public_coordinate(value: Decimal) -> float:
    return float(value.quantize(PUBLIC_DECIMALS))


def citizen_status(stage: ReportStage) -> str:
    return CITIZEN_STAGE_TEXT[stage]


def stage_label(stage: ReportStage) -> str:
    return STAGE_LABELS[stage]


# ----------------------------------------------------------------------------- lookups


async def incident_ids_for(
    session: AsyncSession, report_ids: Sequence[uuid.UUID]
) -> dict[uuid.UUID, uuid.UUID]:
    if not report_ids:
        return {}
    rows = await session.execute(
        select(IncidentReport.report_id, IncidentReport.incident_id).where(
            IncidentReport.report_id.in_(report_ids)
        )
    )
    return {row.report_id: row.incident_id for row in rows}


async def incident_for_report(session: AsyncSession, report_id: uuid.UUID) -> Incident | None:
    return await session.scalar(
        select(Incident)
        .join(IncidentReport, IncidentReport.incident_id == Incident.id)
        .where(IncidentReport.report_id == report_id)
    )


async def match_radius(session: AsyncSession, rw: ReportCategory) -> int:
    if rw.dedup_radius_m:
        return rw.dedup_radius_m
    if rw.legacy_id:
        legacy = await session.get(ReportCategory, rw.legacy_id)
        if legacy is not None and legacy.dedup_radius_m:
            return legacy.dedup_radius_m
    return DEFAULT_MATCH_RADIUS_M


def _within(lat: float, lng: float, radius_m: int) -> Any:
    here = cast(func.ST_SetSRID(func.ST_MakePoint(lng, lat), 4326), Geography(srid=4326))
    return func.ST_DWithin(Incident.location, here, radius_m), func.ST_Distance(
        Incident.location, here
    )


# ----------------------------------------------------------------------------- writes


def _area(report: Report) -> str | None:
    return report.reported_district or report.district or report.reported_region or report.region


async def create_from_report(
    session: AsyncSession, report: Report, actor: User | None
) -> Incident | None:
    """Create the incident for a newly verified report, unless it already has one."""
    if await incident_for_report(session, report.id) is not None:
        return None
    rw_id = report.web_category_id
    if rw_id is None:
        rw_id = await session.scalar(
            select(ReportCategory.web_parent_id).where(ReportCategory.id == report.category_id)
        )
    if rw_id is None:  # pragma: no cover - every legacy category maps to an RW parent
        return None
    title_base = report.subtype_label or await session.scalar(
        select(ReportCategory.name).where(ReportCategory.id == rw_id)
    )
    title = f"{title_base} · {report.road}" if report.road else str(title_base)
    incident = Incident(
        title=title[:200],
        web_category_id=rw_id,
        primary_report_id=report.id,
        road=report.road,
        area=_area(report),
    )
    incident.set_location(report.latitude, report.longitude)
    session.add(incident)
    await session.flush()
    session.add(
        IncidentReport(
            incident_id=incident.id,
            report_id=report.id,
            link_type=IncidentLinkType.PRIMARY.value,
            linked_by_id=actor.id if actor else None,
        )
    )
    return incident


async def link_report(
    session: AsyncSession,
    incident: Incident,
    report: Report,
    link_type: IncidentLinkType,
    actor: User | None,
) -> bool:
    """Link ``report`` to ``incident`` unless it already belongs to one."""
    if await incident_for_report(session, report.id) is not None:
        return False
    session.add(
        IncidentReport(
            incident_id=incident.id,
            report_id=report.id,
            link_type=link_type.value,
            linked_by_id=actor.id if actor else None,
        )
    )
    incident.updated_at = datetime.now(UTC)
    return True


async def touch_for_report(session: AsyncSession, report_id: uuid.UUID) -> None:
    """Bump ``updated_at`` of the incident whose primary report just changed."""
    incident = await session.scalar(select(Incident).where(Incident.primary_report_id == report_id))
    if incident is not None:
        incident.updated_at = datetime.now(UTC)


async def matchable_incident(
    session: AsyncSession,
    incident_id: uuid.UUID,
    rw: ReportCategory,
    latitude: float,
    longitude: float,
) -> Incident:
    """The incident a reporter confirmed, if it is open, of the same RW category and
    within the category's matching radius; otherwise 422 ``INCIDENT_NOT_FOUND``."""
    radius = await match_radius(session, rw)
    within, _distance = _within(latitude, longitude, radius)
    incident = await session.scalar(
        select(Incident)
        .join(Report, Report.id == Incident.primary_report_id)
        .where(
            Incident.id == incident_id,
            Incident.web_category_id == rw.id,
            Report.stage.not_in(list(MATCHABLE_EXCLUDED)),
            within,
        )
    )
    if incident is None:
        raise incident_not_found()
    return incident


# ----------------------------------------------------------------------------- reads


async def nearby(
    session: AsyncSession, rw: ReportCategory, latitude: float, longitude: float
) -> list[tuple[Incident, float]]:
    radius = await match_radius(session, rw)
    within, distance = _within(latitude, longitude, radius)
    rows = await session.execute(
        select(Incident, distance.label("distance"))
        .join(Report, Report.id == Incident.primary_report_id)
        .where(
            Incident.web_category_id == rw.id,
            Report.stage.not_in(list(MATCHABLE_EXCLUDED)),
            within,
        )
        .options(*INCIDENT_LOAD_OPTIONS)
        .order_by(distance, Incident.id)
        .limit(MAX_NEARBY)
    )
    return [(incident, float(d)) for incident, d in rows.all()]


async def staff_scope(
    session: AsyncSession,
    stmt: Select[tuple[Incident]],
    user: User,
    organization: uuid.UUID | None,
) -> Select[tuple[Incident]]:
    """Incidents whose primary report the caller may see as staff."""
    stmt = stmt.join(Report, Report.id == Incident.primary_report_id)
    if not user.has_permissions(PermissionCode.REPORTS_READ_ALL):
        agencies = await reports_service.active_agency_ids(session, user.id)
        stmt = stmt.where(Report.assigned_agency_id.in_(agencies or [uuid.uuid4()]))
    if organization is not None:
        stmt = stmt.where(Report.assigned_agency_id == organization)
    return stmt


async def list_incidents(
    session: AsyncSession,
    *,
    params: WebListParams,
    staff: bool,
    user: User,
    organization: uuid.UUID | None,
    rw: ReportCategory | None = None,
    stage: ReportStage | None = None,
    severity: str | None = None,
    area: str | None = None,
    search: str | None = None,
    bbox: BoundingBox | None = None,
) -> tuple[list[Incident], str | None, int]:
    stmt = select(Incident)
    if staff:
        stmt = await staff_scope(session, stmt, user, organization)
    else:
        stmt = stmt.join(Report, Report.id == Incident.primary_report_id)
    if rw is not None:
        stmt = stmt.where(Incident.web_category_id == rw.id)
    if stage is not None:
        stmt = stmt.where(Report.stage == stage)
    if severity is not None:
        stmt = stmt.where(Report.severity == severity)
    if area:
        stmt = stmt.where(Incident.area.ilike(_like(area)))
    if search:
        pattern = _like(search)
        stmt = stmt.where(or_(Incident.title.ilike(pattern), Incident.road.ilike(pattern)))
    if bbox is not None:
        envelope = func.ST_MakeEnvelope(
            bbox.min_lng, bbox.min_lat, bbox.max_lng, bbox.max_lat, 4326
        )
        stmt = stmt.where(
            func.ST_Intersects(Incident.location, cast(envelope, Geography(srid=4326)))
        )
    return await keyset_page(
        session,
        stmt,
        updated_col=Incident.updated_at,
        id_col=Incident.id,
        params=params,
        options=INCIDENT_LOAD_OPTIONS,
    )


def _like(text: str) -> str:
    escaped = text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{escaped}%"


async def get_incident(session: AsyncSession, incident_id: uuid.UUID) -> Incident | None:
    return await session.scalar(
        select(Incident).where(Incident.id == incident_id).options(*INCIDENT_LOAD_OPTIONS)
    )


async def staff_can_see(
    session: AsyncSession, incident: Incident, user: User, organization: uuid.UUID | None
) -> bool:
    stmt = await staff_scope(session, select(Incident.id), user, organization)  # type: ignore[arg-type]
    return (await session.scalar(stmt.where(Incident.id == incident.id))) is not None
