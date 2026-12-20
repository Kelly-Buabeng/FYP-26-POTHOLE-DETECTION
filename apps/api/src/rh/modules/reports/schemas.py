"""Report and report-category schemas (the report request/response contract).

Documented for clients in ``docs/api/REPORTS.md``; keep the two in sync.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta

from pydantic import Field, field_validator

from rh.core.schemas import APIModel, RequestModel
from rh.modules.media.schemas import MediaOut
from rh.modules.reports.models import (
    LocationSource,
    MatchDecision,
    Recurrence,
    ReportPriority,
    ReportSeverity,
    ReportSource,
    ReportStatus,
    TrafficImpact,
)

#: Allowed clock skew for ``captured_at`` in the future.
CAPTURED_AT_MAX_SKEW = timedelta(minutes=5)
#: Oldest accepted ``captured_at``: a hazard photographed longer ago says little about the
#: road today (and leaves room for reports queued offline for days).
CAPTURED_AT_MAX_AGE = timedelta(days=30)
MAX_MEDIA_PER_REPORT = 3
#: Description limit on the existing (mobile) route; the web route allows 2000 (F-17).
MAX_DESCRIPTION_LENGTH = 1000
MAX_WEB_DESCRIPTION_LENGTH = 2000


def check_captured_at(value: datetime | None, name: str) -> datetime | None:
    """D-11 bound shared by every report route: not in the future (5 min skew), at most
    30 days ago. A value without a timezone is UTC (Ghana is UTC+0)."""
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=UTC)
    now = datetime.now(UTC)
    if value > now + CAPTURED_AT_MAX_SKEW:
        raise ValueError(f"{name} cannot be in the future")
    if value < now - CAPTURED_AT_MAX_AGE:
        raise ValueError(f"{name} cannot be more than 30 days ago")
    return value


# ----------------------------------------------------------------------------- categories


class CategoryOut(APIModel):
    id: uuid.UUID
    code: str = Field(description="Stable code, e.g. `pothole` or `pothole.large`.")
    name: str
    description: str | None
    requires_photo: bool
    expires_after_hours: int | None = Field(
        description="Transient hazards expire after this many hours; `null` = until resolved."
    )
    default_priority: ReportPriority


class CategoryTreeOut(CategoryOut):
    subcategories: list[CategoryOut] = Field(default_factory=list)


class CategoryRef(APIModel):
    code: str
    name: str


# ----------------------------------------------------------------------------- reports


class LocationIn(RequestModel):
    latitude: float = Field(ge=-90, le=90, description="WGS84 latitude, e.g. 5.6505.")
    longitude: float = Field(ge=-180, le=180, description="WGS84 longitude, e.g. -0.1962.")
    accuracy_m: float | None = Field(
        default=None, ge=0, le=100_000, description="GPS horizontal accuracy in metres."
    )


class ReportCreate(RequestModel):
    category: str = Field(
        min_length=1, max_length=64, description="Top-level category code, e.g. `pothole`."
    )
    subcategory: str | None = Field(
        default=None,
        min_length=1,
        max_length=64,
        description=(
            "Subcategory code of `category`, e.g. `pothole.large` (the short form `large` "
            "is also accepted)."
        ),
    )
    description: str | None = Field(default=None, max_length=MAX_DESCRIPTION_LENGTH)
    location: LocationIn
    location_description: str | None = Field(
        default=None, max_length=255, description="Landmark / street, e.g. 'Near Night Market'."
    )
    captured_at: datetime | None = Field(
        default=None,
        description=(
            "When the photo/observation was taken (ISO-8601; no timezone = UTC). "
            "Not in the future, at most 30 days ago."
        ),
    )
    media_ids: list[uuid.UUID] = Field(
        default_factory=list,
        max_length=MAX_MEDIA_PER_REPORT,
        description="Up to 3 `media_id`s from `POST /uploads`, already uploaded.",
    )
    client_request_id: str | None = Field(
        default=None,
        min_length=1,
        max_length=64,
        description=(
            "Client-generated idempotency key (e.g. a UUID). Resending the same key returns "
            "the report created the first time (200) instead of creating a duplicate."
        ),
    )

    # Optional observation details (audit F-16). Additive: older clients omit them.
    road: str | None = Field(default=None, max_length=200, description="Road name.")
    landmark: str | None = Field(default=None, max_length=200, description="Nearby landmark.")
    reported_region: str | None = Field(
        default=None, max_length=100, description="Region as typed by the reporter."
    )
    reported_district: str | None = Field(
        default=None, max_length=100, description="District as typed by the reporter."
    )
    recurrence: Recurrence | None = None
    traffic_impact: TrafficImpact | None = None
    obstruction: str | None = Field(default=None, max_length=200, description="What is obstructed.")
    location_source: LocationSource | None = None
    match_decision: MatchDecision | None = None

    @field_validator(
        "description",
        "location_description",
        "subcategory",
        "road",
        "landmark",
        "reported_region",
        "reported_district",
        "obstruction",
    )
    @classmethod
    def _empty_to_none(cls, value: str | None) -> str | None:
        return value or None

    @field_validator("category", "subcategory")
    @classmethod
    def _lower_codes(cls, value: str | None) -> str | None:
        return value.lower() if value else value

    @field_validator("captured_at")
    @classmethod
    def _captured_at_not_future(cls, value: datetime | None) -> datetime | None:
        return check_captured_at(value, "captured_at")

    @field_validator("media_ids")
    @classmethod
    def _unique_media(cls, value: list[uuid.UUID]) -> list[uuid.UUID]:
        if len(set(value)) != len(value):
            raise ValueError("media_ids must not contain duplicates")
        return value


class LocationOut(APIModel):
    latitude: float
    longitude: float
    accuracy_m: float | None


class AgencyRef(APIModel):
    id: uuid.UUID
    code: str
    name: str


class ReportOut(APIModel):
    """A report as returned to its reporter and to staff.

    ``reporter_id`` is only filled in staff views (callers with ``reports:read_agency``
    / ``reports:read_all``); it is ``null`` in the reporter's own views. Reporter names
    or phone numbers are never included.
    """

    id: uuid.UUID
    reference: str = Field(description="Human-readable reference, e.g. `RW-2026-000123`.")
    status: ReportStatus
    priority: ReportPriority | None
    source: ReportSource
    category: CategoryRef
    subcategory: CategoryRef | None
    description: str | None
    location: LocationOut
    location_description: str | None
    region: str | None
    district: str | None
    captured_at: datetime | None
    submitted_at: datetime
    updated_at: datetime
    resolved_at: datetime | None
    media: list[MediaOut]
    assigned_agency: AgencyRef | None
    reporter_id: uuid.UUID | None = Field(
        default=None, description="Only present (non-null) in staff views."
    )
    # Additive optional fields (audit F-16, F-31); null when not provided.
    road: str | None = None
    landmark: str | None = None
    reported_region: str | None = None
    reported_district: str | None = None
    recurrence: Recurrence | None = None
    traffic_impact: TrafficImpact | None = None
    obstruction: str | None = None
    location_source: LocationSource | None = None
    match_decision: MatchDecision | None = None
    severity: ReportSeverity | None = Field(default=None, description="Set by staff.")
    priority_reason: str | None = Field(default=None, description="Set by staff.")


class StatusHistoryOut(APIModel):
    id: uuid.UUID
    from_status: ReportStatus | None
    to_status: ReportStatus
    note: str | None
    created_at: datetime
    changed_by_id: uuid.UUID | None = Field(
        default=None, description="Only present (non-null) in staff views."
    )
