"""Report business logic: categories, report creation, visibility rules and listings.

Visibility of a single report (``get_visible_report``):

* the reporter (owner view: ``reporter_id`` hidden);
* users with ``reports:read_all`` (staff view);
* users with ``reports:read_agency`` whose *active* membership is in the report's
  ``assigned_agency_id`` (staff view).

Everyone else gets 404 ``REPORT_NOT_FOUND`` so the existence of a report is not
revealed.

Module boundaries: media rows are handled through ``rh.modules.media.service``.
Agency memberships are read from ``rh.modules.agencies.models`` (read-only) because
the agencies module has no service yet; move these two queries there when it does.
"""

from __future__ import annotations

import uuid
from collections.abc import Awaitable, Callable, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from decimal import Decimal
from enum import StrEnum
from typing import Any

from fastapi import Request
from geoalchemy2 import Geography
from sqlalchemy import Select, cast, func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased, selectinload

from rh.core.config import Settings
from rh.core.errors import ConflictError, ForbiddenError, NotFoundError, ValidationAppError
from rh.modules.agencies.models import Agency, AgencyMembership
from rh.modules.audit.service import record_audit
from rh.modules.media import service as media_service
from rh.modules.media.storage import StorageBackend
from rh.modules.reports.geo import BoundingBox, is_within_ghana
from rh.modules.reports.models import (
    CategoryScheme,
    Report,
    ReportCategory,
    ReportEvent,
    ReportPriority,
    ReportSource,
    ReportStage,
    ReportStatus,
    ReportStatusHistory,
)
from rh.modules.reports.references import MAX_REFERENCE_LENGTH, next_reference
from rh.modules.reports.schemas import (
    AgencyRef,
    CategoryOut,
    CategoryRef,
    CategoryTreeOut,
    LocationOut,
    ReportCreate,
    ReportOut,
    StatusHistoryOut,
)
from rh.modules.users.models import User
from rh.modules.users.rbac import PermissionCode

#: Optional observation columns a reporter may send (audit F-16).
OBSERVATION_COLUMNS: tuple[str, ...] = (
    "road",
    "landmark",
    "reported_region",
    "reported_district",
    "recurrence",
    "traffic_impact",
    "obstruction",
    "location_source",
    "match_decision",
)
#: Staff assessment columns (audit F-31); never taken from a reporter's request.
ASSESSMENT_COLUMNS: tuple[str, ...] = ("severity", "priority_reason")

_REPORT_LOAD_OPTIONS = (
    selectinload(Report.category),
    selectinload(Report.subcategory),
    selectinload(Report.media),
)


def report_not_found() -> NotFoundError:
    return NotFoundError("Report not found.", code="REPORT_NOT_FOUND")


# ----------------------------------------------------------------------------- categories


async def list_category_tree(session: AsyncSession) -> list[CategoryTreeOut]:
    """Active top-level categories with their active subcategories, by ``sort_order``."""
    rows = (
        (
            await session.execute(
                select(ReportCategory)
                .where(
                    ReportCategory.is_active.is_(True),
                    # The web taxonomy (RW01..RW22) is only offered on the web routes.
                    ReportCategory.scheme == CategoryScheme.LEGACY.value,
                )
                .order_by(ReportCategory.sort_order, ReportCategory.name)
            )
        )
        .scalars()
        .all()
    )
    tops = [CategoryTreeOut.model_validate(row) for row in rows if row.parent_id is None]
    by_id = {node.id: node for node in tops}
    for row in rows:
        if row.parent_id is not None and row.parent_id in by_id:
            by_id[row.parent_id].subcategories.append(CategoryOut.model_validate(row))
    return tops


async def _resolve_categories(
    session: AsyncSession, data: ReportCreate
) -> tuple[ReportCategory, ReportCategory | None]:
    category = await session.scalar(
        select(ReportCategory).where(
            ReportCategory.code == data.category,
            ReportCategory.parent_id.is_(None),
            ReportCategory.is_active.is_(True),
            ReportCategory.scheme == CategoryScheme.LEGACY.value,
        )
    )
    if category is None:
        raise ValidationAppError(
            "Unknown or inactive category.",
            code="INVALID_CATEGORY",
            details=[{"field": "body.category", "message": "Unknown category code."}],
        )
    if data.subcategory is None:
        return category, None
    codes = {data.subcategory}
    if "." not in data.subcategory:
        codes.add(f"{category.code}.{data.subcategory}")
    subcategory = await session.scalar(
        select(ReportCategory).where(
            ReportCategory.code.in_(codes),
            ReportCategory.parent_id == category.id,
            ReportCategory.is_active.is_(True),
        )
    )
    if subcategory is None:
        raise ValidationAppError(
            f"Subcategory is not a subtype of '{category.code}'.",
            code="INVALID_SUBCATEGORY",
            details=[{"field": "body.subcategory", "message": "Unknown subcategory code."}],
        )
    return category, subcategory


# ----------------------------------------------------------------------------- serialising


async def _agencies_by_id(session: AsyncSession, ids: set[uuid.UUID]) -> dict[uuid.UUID, Agency]:
    if not ids:
        return {}
    rows = (await session.execute(select(Agency).where(Agency.id.in_(ids)))).scalars().all()
    return {agency.id: agency for agency in rows}


def _ref(category: ReportCategory | None) -> CategoryRef | None:
    return CategoryRef(code=category.code, name=category.name) if category else None


async def serialize_reports(
    session: AsyncSession,
    reports: Sequence[Report],
    *,
    staff_view: bool,
    storage: StorageBackend,
    settings: Settings,
) -> list[ReportOut]:
    """Build API objects for reports loaded with ``_REPORT_LOAD_OPTIONS``."""
    agencies = await _agencies_by_id(
        session, {r.assigned_agency_id for r in reports if r.assigned_agency_id}
    )
    result: list[ReportOut] = []
    for report in reports:
        agency = agencies.get(report.assigned_agency_id) if report.assigned_agency_id else None
        media = [await media_service.media_out(m, storage, settings) for m in report.media]
        result.append(
            ReportOut(
                id=report.id,
                reference=report.reference,
                status=report.status,
                priority=report.priority,
                source=report.source,
                category=CategoryRef(code=report.category.code, name=report.category.name),
                subcategory=_ref(report.subcategory),
                description=report.description,
                location=LocationOut(
                    latitude=float(report.latitude),
                    longitude=float(report.longitude),
                    accuracy_m=(
                        float(report.location_accuracy_m)
                        if report.location_accuracy_m is not None
                        else None
                    ),
                ),
                location_description=report.location_description,
                region=report.region,
                district=report.district,
                captured_at=report.captured_at,
                submitted_at=report.submitted_at,
                updated_at=report.updated_at,
                resolved_at=report.resolved_at,
                media=media,
                assigned_agency=(
                    AgencyRef(id=agency.id, code=agency.code, name=agency.name) if agency else None
                ),
                reporter_id=report.reporter_id if staff_view else None,
                **observation_fields(report, staff_view=staff_view),
            )
        )
    return result


def observation_fields(report: Report, *, staff_view: bool) -> dict[str, Any]:
    """The optional observation / assessment columns, keyed by their snake_case name.

    ``priority_reason`` is a staff decision reason: reporters get ``None``.
    """
    fields = {name: getattr(report, name) for name in OBSERVATION_COLUMNS + ASSESSMENT_COLUMNS}
    if not staff_view:
        fields["priority_reason"] = None
    return fields


async def _load_report(session: AsyncSession, report_id: uuid.UUID) -> Report:
    report = await session.scalar(
        select(Report)
        .where(Report.id == report_id)
        .options(*_REPORT_LOAD_OPTIONS)
        .execution_options(populate_existing=True)
    )
    if report is None:  # pragma: no cover - callers pass existing ids
        raise report_not_found()
    return report


# ----------------------------------------------------------------------------- creation


def source_from_header(value: str | None) -> ReportSource:
    """``X-Client-Platform: mobile|web`` -> source; anything else is ``api``."""
    normalised = (value or "").strip().lower()
    if normalised == ReportSource.MOBILE.value:
        return ReportSource.MOBILE
    if normalised == ReportSource.WEB.value:
        return ReportSource.WEB
    return ReportSource.API


async def _find_by_client_request_id(
    session: AsyncSession, reporter_id: uuid.UUID, client_request_id: str
) -> Report | None:
    return await session.scalar(
        select(Report)
        .where(Report.reporter_id == reporter_id, Report.client_request_id == client_request_id)
        .options(*_REPORT_LOAD_OPTIONS)
        .execution_options(populate_existing=True)
    )


@dataclass
class NewReport:
    """Everything needed to insert a report, whichever route it came from."""

    category: ReportCategory
    subcategory: ReportCategory | None
    description: str | None
    latitude: float
    longitude: float
    accuracy_m: float | None
    location_description: str | None
    captured_at: datetime | None
    media_ids: Sequence[uuid.UUID]
    client_request_id: str | None
    observation: dict[str, str | None] = field(default_factory=dict)
    web_category: ReportCategory | None = None
    subtype_label: str | None = None
    #: The category whose ``requires_photo`` applies (default: subcategory or category).
    photo_category: ReportCategory | None = None
    #: Set by the web route: a retry with the same key and a different body is a 409.
    fingerprint: str | None = None
    #: Runs after the report row exists and before the commit (e.g. incident linking).
    on_insert: Callable[[Report], Awaitable[None]] | None = None


class IdempotencyConflictError(ConflictError):
    code = "IDEMPOTENCY_CONFLICT"
    message = "This retry key was already used for a different report."


CategoryResolver = Callable[[], Awaitable[NewReport]]


async def create_report_record(
    session: AsyncSession,
    *,
    user: User,
    client_request_id: str | None,
    build: CategoryResolver,
    source: ReportSource,
    settings: Settings,
    request: Request | None = None,
    fingerprint: str | None = None,
) -> tuple[Report, bool]:
    """Insert a report (shared by the mobile and web routes); returns ``(report, created)``.

    ``build`` resolves categories and inputs; it runs only when no earlier report with
    ``client_request_id`` exists, so an idempotent retry returns the original report
    exactly as before. With ``fingerprint`` (web routes), a retry whose body differs
    from the original raises 409 ``IDEMPOTENCY_CONFLICT``. Commits.
    """
    user_id = user.id  # survive a rollback (expired attributes cannot lazy-load in async)

    async def _existing() -> Report | None:
        if client_request_id is None:
            return None
        found = await _find_by_client_request_id(session, user_id, client_request_id)
        if (
            found is not None
            and fingerprint is not None
            and found.request_fingerprint != fingerprint
        ):
            raise IdempotencyConflictError(
                details=[
                    {"field": "header.Idempotency-Key", "message": "Same key, different body."}
                ]
            )
        return found

    if (existing := await _existing()) is not None:
        return existing, False

    new = await build()
    category, subcategory = new.category, new.subcategory

    if not is_within_ghana(new.latitude, new.longitude):
        raise ValidationAppError(
            "The location must be inside Ghana.",
            code="LOCATION_OUTSIDE_GHANA",
            details=[{"field": "body.location", "message": "Point is outside Ghana."}],
        )

    try:
        media = await media_service.lock_attachable_media(session, new.media_ids, user_id)
    except ValidationAppError:
        # A concurrent retry with the same key may have attached these media already.
        if (existing := await _existing()) is not None:
            return existing, False
        raise

    priority_category = subcategory or category
    photo_category = new.photo_category or priority_category
    if settings.reports_require_photo and photo_category.requires_photo and not media:
        raise ValidationAppError(
            f"A photo is required for '{photo_category.name}' reports.",
            code="PHOTO_REQUIRED",
            details=[{"field": "body.media_ids", "message": "Attach at least one photo."}],
        )

    # Database transaction time, so submitted_at == created_at == updated_at on insert.
    submitted_at = await session.scalar(select(func.now())) or datetime.now(UTC)
    report = Report(
        id=uuid.uuid4(),
        reference=await next_reference(session, submitted_at),
        reporter_id=user_id,
        category_id=category.id,
        subcategory_id=subcategory.id if subcategory else None,
        description=new.description,
        location_accuracy_m=(
            Decimal(str(new.accuracy_m)).quantize(Decimal("0.01"))
            if new.accuracy_m is not None
            else None
        ),
        location_description=new.location_description,
        status=ReportStatus.SUBMITTED,
        stage=ReportStage.REPORTED,
        version=1,
        priority=ReportPriority(priority_category.default_priority),
        submitted_at=submitted_at,
        captured_at=new.captured_at,
        source=source,
        client_request_id=client_request_id,
        web_category_id=new.web_category.id if new.web_category else None,
        subtype_label=new.subtype_label,
        request_fingerprint=fingerprint,
        **{name: value for name, value in new.observation.items() if value is not None},
    )
    report.set_location(new.latitude, new.longitude)
    session.add(report)
    session.add(
        ReportStatusHistory(
            report_id=report.id,
            from_status=None,
            to_status=ReportStatus.SUBMITTED,
            changed_by_id=user_id,
        )
    )
    session.add(
        ReportEvent(
            report_id=report.id,
            action="created",
            from_stage=None,
            to_stage=ReportStage.REPORTED,
            actor_id=user_id,
            public=True,
            version=1,
        )
    )
    media_service.attach_media(media, report.id)
    if new.on_insert is not None:
        await new.on_insert(report)
    await record_audit(
        session,
        action="report.created",
        entity_type="report",
        entity_id=report.id,
        actor_user_id=user_id,
        details={
            "reference": report.reference,
            "category": category.code,
            "subcategory": subcategory.code if subcategory else None,
            "web_category": new.web_category.code if new.web_category else None,
            "media_count": len(media),
            "source": source.value,
        },
        request=request,
    )
    try:
        await session.flush()
        await session.commit()
    except IntegrityError:
        await session.rollback()
        # Lost the race against a concurrent request with the same client_request_id.
        if (existing := await _existing()) is not None:
            return existing, False
        raise

    return await _load_report(session, report.id), True


async def create_report(
    session: AsyncSession,
    *,
    user: User,
    data: ReportCreate,
    source: ReportSource,
    storage: StorageBackend,
    settings: Settings,
    request: Request | None = None,
) -> tuple[ReportOut, bool]:
    """Create a report from the mobile/API route; returns ``(report, created)``. Commits.

    ``created`` is False when ``client_request_id`` matched an earlier report of the
    same user (idempotent retry); that report is returned unchanged.
    """

    async def _build() -> NewReport:
        category, subcategory = await _resolve_categories(session, data)
        return NewReport(
            category=category,
            subcategory=subcategory,
            description=data.description,
            latitude=data.location.latitude,
            longitude=data.location.longitude,
            accuracy_m=data.location.accuracy_m,
            location_description=data.location_description,
            captured_at=data.captured_at,
            media_ids=data.media_ids,
            client_request_id=data.client_request_id,
            observation={
                name: (value.value if isinstance(value, StrEnum) else value)
                for name in OBSERVATION_COLUMNS
                if (value := getattr(data, name)) is not None
            },
        )

    report, created = await create_report_record(
        session,
        user=user,
        client_request_id=data.client_request_id,
        build=_build,
        source=source,
        settings=settings,
        request=request,
    )
    (out,) = await serialize_reports(
        session, [report], staff_view=False, storage=storage, settings=settings
    )
    return out, created


# ----------------------------------------------------------------------------- reading


async def active_agency_ids(session: AsyncSession, user_id: uuid.UUID) -> set[uuid.UUID]:
    rows = await session.execute(
        select(AgencyMembership.agency_id)
        .join(Agency, Agency.id == AgencyMembership.agency_id)
        .where(
            AgencyMembership.user_id == user_id,
            AgencyMembership.is_active.is_(True),
            Agency.is_active.is_(True),
        )
    )
    return set(rows.scalars().all())


def is_staff(user: User) -> bool:
    return user.has_permissions(PermissionCode.REPORTS_READ_ALL) or user.has_permissions(
        PermissionCode.REPORTS_READ_AGENCY
    )


async def staff_can_see(session: AsyncSession, user: User, report: Report) -> bool:
    if user.has_permissions(PermissionCode.REPORTS_READ_ALL):
        return True
    if user.has_permissions(PermissionCode.REPORTS_READ_AGENCY) and report.assigned_agency_id:
        return report.assigned_agency_id in await active_agency_ids(session, user.id)
    return False


async def get_visible_report(
    session: AsyncSession, report_ref: str, user: User
) -> tuple[Report, bool]:
    """Find a report by UUID or reference that ``user`` may see.

    Returns ``(report, staff_view)``; raises 404 ``REPORT_NOT_FOUND`` otherwise.
    """
    stmt = select(Report).options(*_REPORT_LOAD_OPTIONS)
    try:
        stmt = stmt.where(Report.id == uuid.UUID(report_ref))
    except ValueError:
        if len(report_ref) > MAX_REFERENCE_LENGTH:
            raise report_not_found() from None
        stmt = stmt.where(Report.reference == report_ref.upper())
    report = await session.scalar(stmt)
    if report is None:
        raise report_not_found()
    staff_view = await staff_can_see(session, user, report)
    if not staff_view and report.reporter_id != user.id:
        raise report_not_found()
    return report, staff_view


async def get_report(
    session: AsyncSession,
    report_ref: str,
    user: User,
    *,
    storage: StorageBackend,
    settings: Settings,
) -> ReportOut:
    report, staff_view = await get_visible_report(session, report_ref, user)
    (out,) = await serialize_reports(
        session, [report], staff_view=staff_view, storage=storage, settings=settings
    )
    return out


async def get_report_history(
    session: AsyncSession, report_ref: str, user: User
) -> list[StatusHistoryOut]:
    report, staff_view = await get_visible_report(session, report_ref, user)
    rows = (
        (
            await session.execute(
                select(ReportStatusHistory)
                .where(ReportStatusHistory.report_id == report.id)
                .order_by(ReportStatusHistory.created_at, ReportStatusHistory.id)
            )
        )
        .scalars()
        .all()
    )
    return [
        StatusHistoryOut(
            id=row.id,
            from_status=row.from_status,
            to_status=row.to_status,
            note=row.note,
            created_at=row.created_at,
            changed_by_id=row.changed_by_id if staff_view else None,
        )
        for row in rows
    ]


async def _paginate(
    session: AsyncSession, stmt: Select[tuple[Report]], *, offset: int, limit: int
) -> tuple[list[Report], int]:
    total = await session.scalar(select(func.count()).select_from(stmt.order_by(None).subquery()))
    rows = (
        (
            await session.execute(
                stmt.options(*_REPORT_LOAD_OPTIONS)
                .order_by(Report.submitted_at.desc(), Report.id.desc())
                .offset(offset)
                .limit(limit)
            )
        )
        .scalars()
        .all()
    )
    return list(rows), int(total or 0)


async def list_my_reports(
    session: AsyncSession,
    user: User,
    *,
    status: ReportStatus | None,
    offset: int,
    limit: int,
    storage: StorageBackend,
    settings: Settings,
) -> tuple[list[ReportOut], int]:
    stmt = select(Report).where(Report.reporter_id == user.id)
    if status is not None:
        stmt = stmt.where(Report.status == status)
    reports, total = await _paginate(session, stmt, offset=offset, limit=limit)
    items = await serialize_reports(
        session, reports, staff_view=False, storage=storage, settings=settings
    )
    return items, total


async def list_reports_for_staff(
    session: AsyncSession,
    user: User,
    *,
    status: ReportStatus | None = None,
    category: str | None = None,
    priority: ReportPriority | None = None,
    submitted_from: datetime | None = None,
    submitted_to: datetime | None = None,
    bbox: BoundingBox | None = None,
    offset: int,
    limit: int,
    storage: StorageBackend,
    settings: Settings,
) -> tuple[list[ReportOut], int]:
    """Staff listing. ``reports:read_all`` sees everything; ``reports:read_agency``
    only reports assigned to the user's active agencies."""
    if not is_staff(user):
        raise ForbiddenError(
            "You do not have permission to list reports.", code="INSUFFICIENT_PERMISSIONS"
        )
    stmt = select(Report)
    if not user.has_permissions(PermissionCode.REPORTS_READ_ALL):
        agency_ids = await active_agency_ids(session, user.id)
        if not agency_ids:
            return [], 0
        stmt = stmt.where(Report.assigned_agency_id.in_(agency_ids))
    if status is not None:
        stmt = stmt.where(Report.status == status)
    if priority is not None:
        stmt = stmt.where(Report.priority == priority)
    if category:
        cat = aliased(ReportCategory)
        sub = aliased(ReportCategory)
        code = category.lower()
        stmt = (
            stmt.join(cat, cat.id == Report.category_id)
            .outerjoin(sub, sub.id == Report.subcategory_id)
            .where(or_(cat.code == code, sub.code == code))
        )
    if submitted_from is not None:
        stmt = stmt.where(Report.submitted_at >= submitted_from)
    if submitted_to is not None:
        stmt = stmt.where(Report.submitted_at <= submitted_to)
    if bbox is not None:
        envelope = func.ST_MakeEnvelope(
            bbox.min_lng, bbox.min_lat, bbox.max_lng, bbox.max_lat, 4326
        )
        stmt = stmt.where(func.ST_Intersects(Report.location, cast(envelope, Geography(srid=4326))))
    reports, total = await _paginate(session, stmt, offset=offset, limit=limit)
    items = await serialize_reports(
        session, reports, staff_view=True, storage=storage, settings=settings
    )
    return items, total
