"""Web request/response shapes (camelCase). Built from the web's zod models:
``reporting/models.ts`` (report), ``incidents/models.ts`` (stages, severity, priority),
``geospatial/models.ts`` (location) and ``reporting/observation.ts`` (form fields)."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Literal

from pydantic import Field, field_validator

from rh.core.web_contract import CamelModel, CamelRequestModel
from rh.modules.reports.models import LocationSource, MatchDecision, Recurrence, TrafficImpact
from rh.modules.reports.schemas import (
    MAX_MEDIA_PER_REPORT,
    MAX_WEB_DESCRIPTION_LENGTH,
    check_captured_at,
)

#: The web's severity labels (``incidents/models.ts``).
SeverityLabel = Literal["Minor", "Low", "Moderate", "High", "Critical"]
#: Report state in the web's report model.
ReportState = Literal["accepted", "under-review", "approved", "rejected"]


# ----------------------------------------------------------------------------- categories


class WebCategoryOut(CamelModel):
    id: str = Field(description="Web category id, `RW01`..`RW22`.")
    title: str
    group: str | None
    requires_photo: bool
    expires_after_hours: int | None
    legacy_code: str | None = Field(description="Nearest mobile category code.")


# ----------------------------------------------------------------------------- reports


class WebLocationIn(CamelRequestModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    accuracy_metres: float | None = Field(default=None, ge=0, le=100_000)
    source: LocationSource | None = None


class WebLocationOut(CamelModel):
    latitude: float
    longitude: float
    accuracy_metres: float | None
    source: LocationSource | None


class WebReportCreate(CamelRequestModel):
    """``POST /web/reports``. Coordinates are required (decision 4); a road or landmark
    alone is not enough. Owner and organisation always come from the token."""

    category_id: str = Field(min_length=4, max_length=4, description="`RW01`..`RW22`.")
    subtype_label: str | None = Field(
        default=None, max_length=120, description="Free text (subtype ids are unapproved)."
    )
    description: str | None = Field(default=None, max_length=MAX_WEB_DESCRIPTION_LENGTH)
    location: WebLocationIn
    location_description: str | None = Field(default=None, max_length=255)
    road: str | None = Field(default=None, max_length=200)
    landmark: str | None = Field(default=None, max_length=200)
    region: str | None = Field(default=None, max_length=100)
    district: str | None = Field(default=None, max_length=100)
    observed_at: datetime | None = Field(
        default=None, description="ISO-8601; no offset = UTC. Not future, at most 30 days ago."
    )
    recurrence: Recurrence | None = None
    traffic: TrafficImpact | None = None
    obstruction: str | None = Field(default=None, max_length=200)
    match_decision: MatchDecision | None = None
    match_incident_id: uuid.UUID | None = Field(
        default=None, description="With `matchDecision: confirm`: the incident confirmed."
    )
    evidence_ids: list[uuid.UUID] = Field(
        default_factory=list, max_length=MAX_MEDIA_PER_REPORT, description="Up to 3 media ids."
    )
    client_request_id: str | None = Field(
        default=None, min_length=1, max_length=64, description="Or `Idempotency-Key` header."
    )

    @field_validator(
        "subtype_label",
        "description",
        "location_description",
        "road",
        "landmark",
        "region",
        "district",
        "obstruction",
    )
    @classmethod
    def _empty_to_none(cls, value: str | None) -> str | None:
        return value or None

    @field_validator("category_id")
    @classmethod
    def _upper(cls, value: str) -> str:
        return value.upper()

    @field_validator("observed_at")
    @classmethod
    def _observed_window(cls, value: datetime | None) -> datetime | None:
        return check_captured_at(value, "observedAt")

    @field_validator("evidence_ids")
    @classmethod
    def _unique(cls, value: list[uuid.UUID]) -> list[uuid.UUID]:
        if len(set(value)) != len(value):
            raise ValueError("evidenceIds must not contain duplicates")
        return value


class PriorityOut(CamelModel):
    label: str
    reason: str | None


class AgencyOut(CamelModel):
    id: uuid.UUID
    code: str
    name: str


class WebReportOut(CamelModel):
    id: uuid.UUID
    reference: str
    version: int
    reporter_id: uuid.UUID | None = Field(
        description="Your own id in your reports; the reporter in staff views."
    )
    category_id: str | None = Field(description="`RW01`..`RW22`.")
    category_title: str | None
    subtype_label: str | None
    description: str | None
    location: WebLocationOut
    location_description: str | None
    road: str | None
    landmark: str | None
    region: str | None
    district: str | None
    recurrence: Recurrence | None
    traffic: TrafficImpact | None
    obstruction: str | None
    match_decision: MatchDecision | None
    observed_at: datetime = Field(
        description="When the issue was observed; the submission time if none was given."
    )
    accepted_at: datetime
    updated_at: datetime
    resolved_at: datetime | None
    state: ReportState
    stage: str = Field(description="Web stage label, e.g. `Under verification`.")
    stage_code: str = Field(description="Machine code, e.g. `under_verification`.")
    severity: SeverityLabel | None
    priority: PriorityOut | None
    incident_id: uuid.UUID | None
    evidence_ids: list[uuid.UUID]
    assigned_agency: AgencyOut | None
    source: str


class WebReportEventOut(CamelModel):
    id: uuid.UUID
    action: str
    from_stage: str | None
    to_stage: str | None
    note: str | None
    version: int
    at: datetime
    actor_id: uuid.UUID | None = Field(description="Staff views only.")
