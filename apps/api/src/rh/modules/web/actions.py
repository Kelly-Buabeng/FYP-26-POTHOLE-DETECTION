"""Staff actions on reports for the web routes (backend vs web audit F-07).

Every action:

* needs an existing permission of the 4 existing roles (``reports:update_status`` for
  officers and up, ``reports:assign`` for supervisors and up), plus staff visibility of
  the report (agency membership or ``reports:read_all``), narrowed by
  ``X-Organization-Id`` when sent;
* carries the ``version`` the client last read; the row is locked and a stale version is
  ``409 VERSION_CONFLICT`` (optimistic concurrency, nothing is changed);
* carries a decision ``reason`` (staff-only, never shown to the reporter) and an
  optional retry key: the same key and body return the current report, the same key
  with another body is ``409 IDEMPOTENCY_CONFLICT``;
* bumps ``version``, writes a :class:`ReportEvent` and an audit log row, and, when the
  legacy status changes, a :class:`ReportStatusHistory` row.

Transition rules. The web's lifecycle matrix
(``apps/web/docs/workflows/incident-lifecycle.md``) is *proposed, pending approval*.
Only the forward rows it lists are allowed here; anything else is
``409 TRANSITION_NOT_APPROVED``. Not allowed at all until approved: ``Closed ->
Reopened``, merge reversal, ``Transferred`` and ``Expired`` (no approved actor). The
independence rule is enforced: whoever recorded ``Repair completed`` cannot record
``Resolution verified``, and staff cannot verify, reject or merge their own report.
"""

from __future__ import annotations

import hashlib
import json
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

from fastapi import Request
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from rh.core.errors import ConflictError, ForbiddenError, NotFoundError, ValidationAppError
from rh.modules.agencies.models import Agency, AgencyMembership, Team
from rh.modules.audit.service import record_audit
from rh.modules.engagement import service as engagement_service
from rh.modules.incidents import service as incidents_service
from rh.modules.incidents.models import IncidentLinkType
from rh.modules.reports import service as reports_service
from rh.modules.reports.lifecycle import (
    CITIZEN_STAGE_TEXT,
    STAGE_BY_LABEL,
    TERMINAL_STAGES,
    ReportStage,
    legacy_status_for,
)
from rh.modules.reports.models import (
    Report,
    ReportCategory,
    ReportEvent,
    ReportPriority,
    ReportStatusHistory,
)
from rh.modules.users.models import User
from rh.modules.users.rbac import PermissionCode
from rh.modules.web import service
from rh.modules.web.schemas import (
    AssignCommand,
    MergeCommand,
    PriorityCommand,
    ReclassifyCommand,
    RequestEvidenceCommand,
    SeverityCommand,
    StaffCommand,
    StageChange,
    WebReportOut,
)

S = ReportStage
UPDATE = PermissionCode.REPORTS_UPDATE_STATUS
ASSIGN = PermissionCode.REPORTS_ASSIGN

#: Stages the generic stage endpoint may move between, and the permission needed.
#: Verified, Rejected, Duplicate, Prioritized and Assigned have their own actions.
STAGE_TRANSITIONS: dict[tuple[ReportStage, ReportStage], PermissionCode] = {
    (S.REPORTED, S.UNDER_VERIFICATION): UPDATE,
    # "Trusted routing service / authorized routing operator unresolved": supervisors.
    (S.VERIFIED, S.ROUTED): ASSIGN,
    (S.ROUTED, S.ACKNOWLEDGED): UPDATE,
    (S.ACKNOWLEDGED, S.ASSESSMENT_SCHEDULED): UPDATE,
    (S.ASSIGNED, S.REPAIR_SCHEDULED): UPDATE,
    (S.REPAIR_SCHEDULED, S.IN_PROGRESS): UPDATE,
    (S.IN_PROGRESS, S.REPAIR_COMPLETED): UPDATE,
    (S.REPAIR_COMPLETED, S.RESOLUTION_VERIFIED): UPDATE,
    (S.RESOLUTION_VERIFIED, S.CLOSED): UPDATE,
}
#: Pauses the web offers from these stages only (``authority/actions.ts``).
PAUSABLE = frozenset({S.ASSIGNED, S.REPAIR_SCHEDULED, S.IN_PROGRESS})
PAUSES = frozenset({S.AWAITING_RESOURCES, S.ON_HOLD})
#: Side states left by "resume" to the exact stage they were entered from.
RESUMABLE = frozenset({S.AWAITING_RESOURCES, S.ON_HOLD, S.ESCALATED})
#: Escalation is for accepted, open issues ("active eligible state").
NOT_ESCALATABLE = TERMINAL_STAGES | RESUMABLE | {S.TRANSFERRED, S.REPORTED, S.UNDER_VERIFICATION}
#: Targets with their own action endpoint.
DEDICATED_TARGETS = {
    S.VERIFIED: "verify",
    S.REJECTED: "reject",
    S.DUPLICATE: "merge",
    S.PRIORITIZED: "priority",
    S.ASSIGNED: "assign",
}
#: Stages before an issue is accepted (verification work happens here).
INTAKE = frozenset({S.REPORTED, S.UNDER_VERIFICATION})
#: Stages where the report can be assigned or handed over.
ASSIGNABLE = frozenset(
    {
        S.VERIFIED,
        S.ROUTED,
        S.ACKNOWLEDGED,
        S.ASSESSMENT_SCHEDULED,
        S.PRIORITIZED,
        S.ASSIGNED,
        S.REPAIR_SCHEDULED,
        S.IN_PROGRESS,
        S.AWAITING_RESOURCES,
        S.ON_HOLD,
        S.ESCALATED,
    }
)

#: The web's priority wording and the nearest mobile priority (assumption, see WEB.md).
PRIORITY_FOR_LABEL: dict[str, ReportPriority] = {
    "Urgent": ReportPriority.CRITICAL,
    "Next available": ReportPriority.MEDIUM,
    "Planned": ReportPriority.LOW,
}


# ----------------------------------------------------------------------------- errors


def not_approved(message: str, **details: Any) -> ConflictError:
    return ConflictError(
        message,
        code="TRANSITION_NOT_APPROVED",
        details=[{"field": k, "message": str(v)} for k, v in details.items()] or None,
    )


def insufficient(message: str = "You do not have permission for this action.") -> ForbiddenError:
    return ForbiddenError(message, code="INSUFFICIENT_PERMISSIONS")


def require(user: User, permission: PermissionCode) -> None:
    if not user.has_permissions(permission):
        raise insufficient()


# ----------------------------------------------------------------------------- outcome


@dataclass
class Outcome:
    """What an action changed. ``to_stage`` None = no stage change."""

    action: str
    to_stage: ReportStage | None = None
    #: Shown to the reporter (citizen-safe text only).
    public_note: str | None = None
    details: dict[str, Any] = field(default_factory=dict)


Rule = Callable[[AsyncSession, User, Report, Any, uuid.UUID | None], Any]


# ----------------------------------------------------------------------------- rules


async def _last_event_into(
    session: AsyncSession, report: Report, stage: ReportStage
) -> ReportEvent | None:
    return await session.scalar(
        select(ReportEvent)
        .where(ReportEvent.report_id == report.id, ReportEvent.to_stage == stage)
        .order_by(ReportEvent.version.desc())
        .limit(1)
    )


async def _category_code(session: AsyncSession, category_id: uuid.UUID) -> str | None:
    return await session.scalar(select(ReportCategory.code).where(ReportCategory.id == category_id))


def parse_stage(value: str) -> ReportStage:
    raw = value.strip()
    if raw in STAGE_BY_LABEL:
        return STAGE_BY_LABEL[raw]
    try:
        return ReportStage(raw.lower())
    except ValueError:
        raise ValidationAppError(
            "Unknown stage.",
            code="INVALID_STAGE",
            details=[{"field": "body.toStage", "message": f"unknown stage {value!r}"}],
        ) from None


async def rule_stage(
    session: AsyncSession, user: User, report: Report, cmd: StageChange, _org: uuid.UUID | None
) -> Outcome:
    target = parse_stage(cmd.to_stage)
    current = report.stage
    if target in DEDICATED_TARGETS:
        raise not_approved(
            "Use the dedicated action for this stage.", toStage=DEDICATED_TARGETS[target]
        )
    if target == current:
        raise not_approved("The report is already in this stage.")

    if (current, target) in STAGE_TRANSITIONS:
        require(user, STAGE_TRANSITIONS[(current, target)])
        if target is S.RESOLUTION_VERIFIED:
            completed = await _last_event_into(session, report, S.REPAIR_COMPLETED)
            if completed is not None and completed.actor_id == user.id:
                raise ForbiddenError(
                    "Resolution must be verified by someone other than whoever recorded "
                    "the repair as complete.",
                    code="INDEPENDENT_REVIEW_REQUIRED",
                )
    elif (target in PAUSES and current in PAUSABLE) or (
        target is S.ESCALATED and current not in NOT_ESCALATABLE
    ):
        require(user, UPDATE)
    elif current in RESUMABLE:
        entered = await _last_event_into(session, report, current)
        if entered is None or entered.from_stage != target:
            raise not_approved("A paused report can only resume to the stage it left.")
        require(user, ASSIGN)
    else:
        raise not_approved(
            "This stage change is not approved.", fromStage=current.value, toStage=target.value
        )
    return Outcome("stage_changed", to_stage=target, public_note=CITIZEN_STAGE_TEXT[target])


def _not_own(user: User, report: Report) -> None:
    if report.reporter_id == user.id:
        raise ForbiddenError("Staff cannot review their own report.", code="SELF_REVIEW_FORBIDDEN")


async def rule_verify(
    session: AsyncSession, user: User, report: Report, cmd: StaffCommand, _org: uuid.UUID | None
) -> Outcome:
    require(user, UPDATE)
    if report.stage is not S.UNDER_VERIFICATION:
        raise not_approved("Only a report under verification can be verified.")
    _not_own(user, report)
    return Outcome("verified", to_stage=S.VERIFIED, public_note=CITIZEN_STAGE_TEXT[S.VERIFIED])


async def rule_reject(
    session: AsyncSession, user: User, report: Report, cmd: StaffCommand, _org: uuid.UUID | None
) -> Outcome:
    require(user, UPDATE)
    if report.stage is not S.UNDER_VERIFICATION:
        raise not_approved("Only a report under verification can be rejected.")
    _not_own(user, report)
    return Outcome("rejected", to_stage=S.REJECTED, public_note=CITIZEN_STAGE_TEXT[S.REJECTED])


async def rule_reclassify(
    session: AsyncSession,
    user: User,
    report: Report,
    cmd: ReclassifyCommand,
    _org: uuid.UUID | None,
) -> Outcome:
    require(user, UPDATE)
    if report.stage not in INTAKE | {S.VERIFIED}:
        raise not_approved("Reports can only be reclassified during verification.")
    rw = await service.get_web_category(session, cmd.category_id)
    legacy = await session.get(ReportCategory, rw.legacy_id) if rw.legacy_id else None
    if legacy is None:
        raise ValidationAppError("Category has no mapping.", code="INVALID_CATEGORY")
    before = await _category_code(session, report.web_category_id or report.category_id)
    report.web_category_id = rw.id
    report.category_id = legacy.id
    # A legacy subcategory belongs to the old category (composite FK); drop it.
    report.subcategory_id = None
    report.subtype_label = cmd.subtype_label or None
    return Outcome("reclassified", details={"from": before, "to": rw.code})


async def rule_merge(
    session: AsyncSession,
    user: User,
    report: Report,
    cmd: MergeCommand,
    org: uuid.UUID | None,
) -> Outcome:
    require(user, UPDATE)
    if report.stage not in INTAKE:
        raise not_approved("Only a report in intake can be merged as a duplicate.")
    _not_own(user, report)
    try:
        target, staff_view = await service.visible_report(session, cmd.target_report_id, user, org)
    except NotFoundError:
        raise ValidationAppError(
            "Merge target not found.",
            code="MERGE_TARGET_INVALID",
            details=[{"field": "body.targetReportId", "message": "not found"}],
        ) from None
    if not staff_view or target.id == report.id or target.stage in TERMINAL_STAGES:
        raise ValidationAppError(
            "Merge target must be another open report you can work on.",
            code="MERGE_TARGET_INVALID",
            details=[{"field": "body.targetReportId", "message": "not eligible"}],
        )
    report.duplicate_of_id = target.id
    return Outcome(
        "merged",
        to_stage=S.DUPLICATE,
        public_note=CITIZEN_STAGE_TEXT[S.DUPLICATE],
        details={"target_report_id": str(target.id), "target_reference": target.reference},
    )


async def rule_request_evidence(
    session: AsyncSession,
    user: User,
    report: Report,
    cmd: RequestEvidenceCommand,
    _org: uuid.UUID | None,
) -> Outcome:
    require(user, UPDATE)
    if report.stage not in INTAKE:
        raise not_approved("Evidence can only be requested during verification.")
    return Outcome("evidence_requested", public_note=cmd.message_to_reporter.strip())


async def rule_severity(
    session: AsyncSession,
    user: User,
    report: Report,
    cmd: SeverityCommand,
    _org: uuid.UUID | None,
) -> Outcome:
    require(user, UPDATE)
    if report.stage in TERMINAL_STAGES | INTAKE:
        raise not_approved("Severity is assessed on a verified, open report.")
    before = report.severity
    report.severity = service.SEVERITY_BY_LABEL[cmd.severity]
    return Outcome("severity_set", details={"from": before, "to": report.severity})


async def rule_priority(
    session: AsyncSession,
    user: User,
    report: Report,
    cmd: PriorityCommand,
    _org: uuid.UUID | None,
) -> Outcome:
    require(user, UPDATE)
    if report.stage in TERMINAL_STAGES | INTAKE:
        raise not_approved("Priority is set on a verified, open report.")
    before = report.priority_label or (report.priority.value if report.priority else None)
    # Changing a priority someone already set is an override (supervisors and up).
    if report.priority_label is not None and report.priority_label != cmd.priority:
        require(user, ASSIGN)
    report.priority = PRIORITY_FOR_LABEL[cmd.priority]
    report.priority_label = cmd.priority
    report.priority_reason = cmd.reason[:500]
    to_stage = S.PRIORITIZED if report.stage is S.ASSESSMENT_SCHEDULED else None
    return Outcome(
        "priority_set",
        to_stage=to_stage,
        public_note=CITIZEN_STAGE_TEXT[to_stage] if to_stage else None,
        details={"from": before, "to": cmd.priority},
    )


async def rule_assign(
    session: AsyncSession,
    user: User,
    report: Report,
    cmd: AssignCommand,
    _org: uuid.UUID | None,
) -> Outcome:
    require(user, ASSIGN)
    if report.stage not in ASSIGNABLE:
        raise not_approved("This report cannot be assigned in its current stage.")

    def invalid(name: str, message: str) -> ValidationAppError:
        return ValidationAppError(
            "Invalid assignment.",
            code="INVALID_ASSIGNMENT",
            details=[{"field": f"body.{name}", "message": message}],
        )

    agency = await session.get(Agency, cmd.agency_id)
    if agency is None or not agency.is_active:
        raise invalid("agencyId", "unknown or inactive agency")
    # Moving work to an agency you are not part of is a transfer: administrators only.
    if not user.has_permissions(PermissionCode.REPORTS_READ_ALL) and agency.id not in (
        await reports_service.active_agency_ids(session, user.id)
    ):
        raise insufficient("You can only assign within your own agency.")
    if cmd.team_id is not None:
        team = await session.get(Team, cmd.team_id)
        if team is None or team.agency_id != agency.id or not team.is_active:
            raise invalid("teamId", "team is not an active team of this agency")
    if cmd.officer_id is not None:
        member = await session.scalar(
            select(AgencyMembership).where(
                AgencyMembership.user_id == cmd.officer_id,
                AgencyMembership.agency_id == agency.id,
                AgencyMembership.is_active.is_(True),
            )
        )
        officer = await session.get(User, cmd.officer_id)
        if (
            member is None
            or officer is None
            or not officer.is_active
            or not officer.has_permissions(UPDATE)
        ):
            raise invalid("officerId", "not an active staff member of this agency")
    before = {
        "agency": str(report.assigned_agency_id) if report.assigned_agency_id else None,
        "team": str(report.assigned_team_id) if report.assigned_team_id else None,
        "officer": str(report.assigned_officer_id) if report.assigned_officer_id else None,
    }
    report.assigned_agency_id = agency.id
    report.assigned_team_id = cmd.team_id
    report.assigned_officer_id = cmd.officer_id
    to_stage = S.ASSIGNED if report.stage is S.PRIORITIZED else None
    return Outcome(
        "assigned",
        to_stage=to_stage,
        public_note=CITIZEN_STAGE_TEXT[to_stage] if to_stage else None,
        details={
            "from": before,
            "to": {
                "agency": str(agency.id),
                "team": str(cmd.team_id) if cmd.team_id else None,
                "officer": str(cmd.officer_id) if cmd.officer_id else None,
            },
        },
    )


RULES: dict[str, Rule] = {
    "stage": rule_stage,
    "verify": rule_verify,
    "reject": rule_reject,
    "reclassify": rule_reclassify,
    "merge": rule_merge,
    "request-evidence": rule_request_evidence,
    "severity": rule_severity,
    "priority": rule_priority,
    "assign": rule_assign,
}


# ----------------------------------------------------------------------------- runner


def command_fingerprint(action: str, report_id: uuid.UUID, cmd: BaseModel) -> str:
    payload = {
        "action": action,
        "report": str(report_id),
        "body": cmd.model_dump(mode="json", exclude={"key"}),
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode()).hexdigest()


def version_conflict(current: int) -> ConflictError:
    return ConflictError(
        "Changed by another user. Refresh and compare before retrying.",
        code="VERSION_CONFLICT",
        details=[{"field": "body.version", "message": f"current version is {current}"}],
    )


async def _replay(
    session: AsyncSession, user: User, key: str, fingerprint: str
) -> uuid.UUID | None:
    """Report id of an earlier command with this key, if the body matches; else 409."""
    earlier = await session.scalar(
        select(ReportEvent).where(ReportEvent.actor_id == user.id, ReportEvent.request_key == key)
    )
    if earlier is None:
        return None
    if earlier.request_fingerprint != fingerprint:
        raise ConflictError(
            "This retry key was already used for a different request.",
            code="IDEMPOTENCY_CONFLICT",
        )
    return earlier.report_id


async def run_action(
    session: AsyncSession,
    *,
    action: str,
    report_ref: str,
    user: User,
    organization: uuid.UUID | None,
    cmd: StaffCommand,
    key: str | None,
    request: Request,
) -> tuple[WebReportOut, bool]:
    """Run one staff action. Returns ``(report, applied)``; ``applied`` is False for a
    replayed retry (same key and body), which changes nothing."""
    if not reports_service.is_staff(user):
        raise insufficient()
    report, staff_view = await service.visible_report(session, report_ref, user, organization)
    if not staff_view:
        raise insufficient("Staff access to this report is required.")

    fingerprint = command_fingerprint(action, report.id, cmd)
    if key is not None and (earlier := await _replay(session, user, key, fingerprint)):
        if earlier != report.id:
            raise ConflictError(
                "This retry key was already used for a different request.",
                code="IDEMPOTENCY_CONFLICT",
            )
        return await _out(session, report.id), False

    # Lock the row so two staff members cannot both act on the same version.
    locked = await session.scalar(
        select(Report)
        .where(Report.id == report.id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    if locked is None:
        raise reports_service.report_not_found()
    if locked.version != cmd.version:
        raise version_conflict(locked.version)

    outcome: Outcome = await RULES[action](session, user, locked, cmd, organization)

    from_stage = locked.stage
    new_version = locked.version + 1
    locked.version = new_version
    if outcome.to_stage is not None:
        locked.stage = outcome.to_stage
        new_status = legacy_status_for(outcome.to_stage, locked.status)
        if new_status != locked.status:
            session.add(
                ReportStatusHistory(
                    report_id=locked.id,
                    from_status=locked.status,
                    to_status=new_status,
                    changed_by_id=user.id,
                    note=f"web stage: {outcome.to_stage.value}",
                )
            )
            locked.status = new_status
        if outcome.to_stage is S.RESOLUTION_VERIFIED and locked.resolved_at is None:
            locked.resolved_at = datetime.now(UTC)
    locked.updated_at = datetime.now(UTC)

    details = {"reason": cmd.reason, **outcome.details}
    session.add(
        ReportEvent(
            report_id=locked.id,
            action=outcome.action,
            from_stage=from_stage if outcome.to_stage else None,
            to_stage=outcome.to_stage,
            actor_id=user.id,
            note=outcome.public_note,
            public=outcome.public_note is not None,
            version=new_version,
            details=service.json_safe(details),
            request_key=key,
            request_fingerprint=fingerprint if key else None,
        )
    )
    await record_audit(
        session,
        action=f"report.{outcome.action}",
        entity_type="report",
        entity_id=locked.id,
        actor_user_id=user.id,
        details=service.json_safe(
            {
                "reference": locked.reference,
                "version": new_version,
                "from_stage": from_stage.value,
                "to_stage": outcome.to_stage.value if outcome.to_stage else None,
                "organization": str(organization) if organization else None,
                **details,
            }
        ),
        request=request,
    )
    await _after_action(session, locked, outcome, user)
    try:
        await session.flush()
        await session.commit()
    except IntegrityError:
        await session.rollback()
        # Lost a race against the same retry key: answer like a replay.
        if key is not None and await _replay(session, user, key, fingerprint) == report.id:
            return await _out(session, report.id), False
        raise
    return await _out(session, report.id), True


async def _after_action(
    session: AsyncSession, report: Report, outcome: Outcome, actor: User
) -> None:
    """Side effects of an applied action, in the same transaction."""
    # Incidents (F-04): created when a report is verified; a merged duplicate joins the
    # incident of the report it duplicates. Every change to a primary report bumps the
    # incident's ``updatedAt``.
    if outcome.action == "verified":
        await incidents_service.create_from_report(session, report, actor)
    elif outcome.action == "merged" and report.duplicate_of_id is not None:
        target_incident = await incidents_service.incident_for_report(
            session, report.duplicate_of_id
        )
        if target_incident is not None:
            await incidents_service.link_report(
                session, target_incident, report, IncidentLinkType.MERGED, actor
            )
    await incidents_service.touch_for_report(session, report.id)
    # Notifications (F-28): reporter and incident followers, by their topic choices.
    await engagement_service.notify_report_change(
        session,
        report,
        actor_id=actor.id,
        to_stage=outcome.to_stage,
        evidence_message=outcome.public_note if outcome.action == "evidence_requested" else None,
    )


async def _out(session: AsyncSession, report_id: uuid.UUID) -> WebReportOut:
    report = await service.load_web_report(session, report_id)
    (out,) = await service.serialize_web_reports(session, [report], staff_view=True)
    return out
