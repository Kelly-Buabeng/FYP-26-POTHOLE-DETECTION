"""Web lifecycle stages and how they map onto the 10 legacy report statuses.

The web frontend tracks 21 stages (13 primary + 8 alternative, see
``apps/web/docs/workflows/incident-lifecycle.md``). The mobile app knows only the 10
``ReportStatus`` values. Both live in the one PostgreSQL enum type ``report_status``
(the 14 new labels were added with ``ALTER TYPE ... ADD VALUE``, migration 0006):

* ``reports.status`` keeps holding a legacy value only (CHECK constraint), so every
  existing route keeps returning the 10 known statuses;
* ``reports.stage`` holds the web stage (CHECK constraint).

When a stage changes, the legacy status follows :data:`LEGACY_STATUS_FOR_STAGE`. The
side states (awaiting resources, on hold, escalated) keep the legacy status the report
already had, because they pause work rather than move it.

Transition rules in the web docs are *proposed, pending policy approval*; the rules
that are enforced live in ``rh.modules.web.actions`` and deny anything not listed.
"""

from __future__ import annotations

from enum import Enum, StrEnum
from typing import Any

from sqlalchemy import Enum as SAEnum
from sqlalchemy.engine import Dialect
from sqlalchemy.types import TypeDecorator


class ReportStatus(StrEnum):
    """The 10 legacy statuses: what every pre-web route returns and accepts."""

    SUBMITTED = "submitted"
    UNDER_REVIEW = "under_review"
    VERIFIED = "verified"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"
    REJECTED = "rejected"
    DUPLICATE = "duplicate"
    EXPIRED = "expired"


class ReportStage(StrEnum):
    # Primary path (web "primary stages").
    REPORTED = "reported"
    UNDER_VERIFICATION = "under_verification"
    VERIFIED = "verified"
    ROUTED = "routed"
    ACKNOWLEDGED = "acknowledged"
    ASSESSMENT_SCHEDULED = "assessment_scheduled"
    PRIORITIZED = "prioritized"
    ASSIGNED = "assigned"
    REPAIR_SCHEDULED = "repair_scheduled"
    IN_PROGRESS = "in_progress"
    REPAIR_COMPLETED = "repair_completed"
    RESOLUTION_VERIFIED = "resolution_verified"
    CLOSED = "closed"
    # Alternative states.
    REJECTED = "rejected"
    DUPLICATE = "duplicate"
    EXPIRED = "expired"
    TRANSFERRED = "transferred"
    AWAITING_RESOURCES = "awaiting_resources"
    ON_HOLD = "on_hold"
    ESCALATED = "escalated"
    REOPENED = "reopened"


#: The web's display label for each stage (``incidents/models.ts``), exactly.
STAGE_LABELS: dict[ReportStage, str] = {
    ReportStage.REPORTED: "Reported",
    ReportStage.UNDER_VERIFICATION: "Under verification",
    ReportStage.VERIFIED: "Verified",
    ReportStage.ROUTED: "Routed",
    ReportStage.ACKNOWLEDGED: "Acknowledged",
    ReportStage.ASSESSMENT_SCHEDULED: "Assessment scheduled",
    ReportStage.PRIORITIZED: "Prioritized",
    ReportStage.ASSIGNED: "Assigned",
    ReportStage.REPAIR_SCHEDULED: "Repair scheduled",
    ReportStage.IN_PROGRESS: "In progress",
    ReportStage.REPAIR_COMPLETED: "Repair completed",
    ReportStage.RESOLUTION_VERIFIED: "Resolution verified",
    ReportStage.CLOSED: "Closed",
    ReportStage.REJECTED: "Rejected",
    ReportStage.DUPLICATE: "Duplicate",
    ReportStage.EXPIRED: "Expired",
    ReportStage.TRANSFERRED: "Transferred",
    ReportStage.AWAITING_RESOURCES: "Awaiting resources",
    ReportStage.ON_HOLD: "On hold",
    ReportStage.ESCALATED: "Escalated",
    ReportStage.REOPENED: "Reopened",
}
STAGE_BY_LABEL: dict[str, ReportStage] = {label: stage for stage, label in STAGE_LABELS.items()}

#: What a reporter is told for each stage (web lifecycle doc, "Proposed citizen
#: communication"). Staff reasons are never shown to reporters.
CITIZEN_STAGE_TEXT: dict[ReportStage, str] = {
    ReportStage.REPORTED: "Submission received",
    ReportStage.UNDER_VERIFICATION: "Pending verification",
    ReportStage.VERIFIED: "Verified issue",
    ReportStage.ROUTED: "Sent to responsible authority",
    ReportStage.ACKNOWLEDGED: "Acknowledged",
    ReportStage.ASSESSMENT_SCHEDULED: "Assessment planned",
    ReportStage.PRIORITIZED: "Action being prioritized",
    ReportStage.ASSIGNED: "Responsible team assigned",
    ReportStage.REPAIR_SCHEDULED: "Repair planned",
    ReportStage.IN_PROGRESS: "Work underway",
    ReportStage.REPAIR_COMPLETED: "Repair reported complete; verification pending",
    ReportStage.RESOLUTION_VERIFIED: "Resolution verified",
    ReportStage.CLOSED: "Closed",
    ReportStage.REJECTED: "Report not accepted",
    ReportStage.DUPLICATE: "Linked to an existing issue",
    ReportStage.EXPIRED: "Temporary issue expired",
    ReportStage.TRANSFERRED: "Responsibility transferred",
    ReportStage.AWAITING_RESOURCES: "Action awaiting resources",
    ReportStage.ON_HOLD: "Action on hold",
    ReportStage.ESCALATED: "Issue escalated for further attention",
    ReportStage.REOPENED: "Issue under renewed review",
}

#: Nearest legacy status for each stage. ``None`` = keep the current legacy status.
LEGACY_STATUS_FOR_STAGE: dict[ReportStage, ReportStatus | None] = {
    ReportStage.REPORTED: ReportStatus.SUBMITTED,
    ReportStage.UNDER_VERIFICATION: ReportStatus.UNDER_REVIEW,
    ReportStage.VERIFIED: ReportStatus.VERIFIED,
    ReportStage.ROUTED: ReportStatus.VERIFIED,
    ReportStage.ACKNOWLEDGED: ReportStatus.VERIFIED,
    ReportStage.ASSESSMENT_SCHEDULED: ReportStatus.VERIFIED,
    ReportStage.PRIORITIZED: ReportStatus.VERIFIED,
    ReportStage.ASSIGNED: ReportStatus.ASSIGNED,
    ReportStage.REPAIR_SCHEDULED: ReportStatus.ASSIGNED,
    ReportStage.IN_PROGRESS: ReportStatus.IN_PROGRESS,
    # Completion alone is not resolution: the web requires independent verification.
    ReportStage.REPAIR_COMPLETED: ReportStatus.IN_PROGRESS,
    ReportStage.RESOLUTION_VERIFIED: ReportStatus.RESOLVED,
    ReportStage.CLOSED: ReportStatus.CLOSED,
    ReportStage.REJECTED: ReportStatus.REJECTED,
    ReportStage.DUPLICATE: ReportStatus.DUPLICATE,
    ReportStage.EXPIRED: ReportStatus.EXPIRED,
    ReportStage.TRANSFERRED: ReportStatus.UNDER_REVIEW,
    ReportStage.AWAITING_RESOURCES: None,
    ReportStage.ON_HOLD: None,
    ReportStage.ESCALATED: None,
    ReportStage.REOPENED: ReportStatus.UNDER_REVIEW,
}

#: Stage for a legacy status (backfill of existing rows, migration 0007).
STAGE_FOR_LEGACY_STATUS: dict[ReportStatus, ReportStage] = {
    ReportStatus.SUBMITTED: ReportStage.REPORTED,
    ReportStatus.UNDER_REVIEW: ReportStage.UNDER_VERIFICATION,
    ReportStatus.VERIFIED: ReportStage.VERIFIED,
    ReportStatus.ASSIGNED: ReportStage.ASSIGNED,
    ReportStatus.IN_PROGRESS: ReportStage.IN_PROGRESS,
    ReportStatus.RESOLVED: ReportStage.RESOLUTION_VERIFIED,
    ReportStatus.CLOSED: ReportStage.CLOSED,
    ReportStatus.REJECTED: ReportStage.REJECTED,
    ReportStatus.DUPLICATE: ReportStage.DUPLICATE,
    ReportStatus.EXPIRED: ReportStage.EXPIRED,
}

#: Stages after which nothing more happens (closed, or not a real issue).
TERMINAL_STAGES = frozenset(
    {ReportStage.CLOSED, ReportStage.REJECTED, ReportStage.DUPLICATE, ReportStage.EXPIRED}
)

#: Labels of the ``report_status`` PostgreSQL enum, in creation order: the 10 legacy
#: values (migration 0002), then the stage values added by migration 0006.
REPORT_STATUS_DB_LABELS: tuple[str, ...] = tuple(s.value for s in ReportStatus) + tuple(
    s.value for s in ReportStage if s.value not in {r.value for r in ReportStatus}
)
NEW_STAGE_DB_LABELS: tuple[str, ...] = REPORT_STATUS_DB_LABELS[len(ReportStatus) :]


def legacy_status_for(stage: ReportStage, current: ReportStatus) -> ReportStatus:
    """The legacy status a report should have once it reaches ``stage``."""
    mapped = LEGACY_STATUS_FOR_STAGE[stage]
    return current if mapped is None else mapped


def in_check(column: str, values: tuple[str, ...]) -> str:
    listed = ", ".join("'" + value + "'" for value in values)
    return f"{column} IN ({listed})"


class StatusLabelType(TypeDecorator[Any]):
    """A column of the shared ``report_status`` enum type, read as a given Python enum.

    ``reports.status`` reads as :class:`ReportStatus` and ``reports.stage`` as
    :class:`ReportStage` even though both columns use the same PostgreSQL type.
    """

    impl = SAEnum(
        *REPORT_STATUS_DB_LABELS,
        name="report_status",
        create_constraint=False,
        validate_strings=True,
    )
    cache_ok = True

    def __init__(self, enum_cls: type[StrEnum]) -> None:
        super().__init__()
        self.enum_cls = enum_cls

    def process_bind_param(self, value: Any, dialect: Dialect) -> str | None:
        if value is None:
            return None
        return str(value.value if isinstance(value, Enum) else value)

    def process_result_value(self, value: Any, dialect: Dialect) -> StrEnum | None:
        return None if value is None else self.enum_cls(value)
