"""Backend vs web audit, work package 3: staff actions on the web routes (F-07).

Requests replay the web's staff command (``apps/web/src/features/authority/service.ts``
``Command``: ``version``, ``reason``, ``key`` plus the action's fields). Every action is
permission-checked with the 4 existing roles, version-checked and audited.
"""

from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any

import pytest
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from rh.modules.agencies.models import Agency
from rh.modules.audit.models import AuditLog
from rh.modules.reports.lifecycle import ReportStage, legacy_status_for
from rh.modules.reports.models import Report, ReportEvent, ReportStatusHistory
from rh.modules.users.models import User
from rh.seed import seed_categories, seed_rbac
from tests.factories import (
    add_membership,
    auth_headers,
    create_agency,
    create_user,
    use_local_storage,
)
from tests.web_shapes import LEGACY_STATUSES, assert_web_report

WEB = "/api/v1/web"
REASON = "Checked the photo and the location."
LONG_TEXT = "x" * 1001


@pytest.fixture(autouse=True)
async def _seed(app: FastAPI, db_session: AsyncSession, tmp_path: Path) -> None:
    await seed_rbac(db_session)
    await seed_categories(db_session)
    use_local_storage(app, tmp_path)


def form() -> dict[str, Any]:
    return {
        "categoryId": "RW01",
        "subtypeLabel": "Potholes",
        "description": "Pothole on Castle Road.",
        "location": {"latitude": 5.558, "longitude": -0.184},
        "matchDecision": "none",
        "evidenceIds": [],
    }


async def staff_in(db: AsyncSession, agency: Agency, role: str = "authority_officer") -> User:
    user = await create_user(db, roles=[role])
    await add_membership(db, user, agency)
    return user


async def report_at(
    client: AsyncClient,
    db: AsyncSession,
    stage: ReportStage,
    agency: Agency | None,
    reporter: User | None = None,
) -> Report:
    """A web-submitted report moved straight to ``stage`` and assigned to ``agency``."""
    reporter = reporter or await create_user(db)
    created = await client.post(f"{WEB}/reports", json=form(), headers=auth_headers(reporter))
    assert created.status_code == 201, created.text
    report = await db.get(Report, uuid.UUID(created.json()["id"]))
    assert report is not None
    report.stage = stage
    report.status = legacy_status_for(stage, report.status)
    report.assigned_agency_id = agency.id if agency else None
    await db.flush()
    return report


async def act(
    client: AsyncClient,
    user: User,
    report: Report | str,
    action: str,
    *,
    version: int | None = None,
    headers: dict[str, str] | None = None,
    **fields: Any,
) -> Any:
    ref = report if isinstance(report, str) else str(report.id)
    if version is None and isinstance(report, Report):
        version = report.version
    body = {"version": version, "reason": REASON, **fields}
    return await client.post(
        f"{WEB}/reports/{ref}/actions/{action}",
        json=body,
        headers={**auth_headers(user), **(headers or {})},
    )


def code(response: Any) -> str:
    return str(response.json()["error"]["code"])


# ----------------------------------------------------------------------------- verify


async def test_officer_verifies_report(client: AsyncClient, db_session: AsyncSession) -> None:
    agency, _ = await create_agency(db_session)
    officer = await staff_in(db_session, agency)
    report = await report_at(client, db_session, ReportStage.UNDER_VERIFICATION, agency)

    response = await act(client, officer, report, "verify")
    assert response.status_code == 200, response.text
    body = response.json()
    assert_web_report(body)
    assert (body["stage"], body["stageCode"], body["state"]) == ("Verified", "verified", "approved")
    assert body["version"] == 2

    # Mobile view: a legacy status, with a status history row and an audit row.
    mobile = await client.get(f"/api/v1/reports/{report.id}", headers=auth_headers(officer))
    assert mobile.json()["status"] == "verified"
    history = (
        await db_session.execute(
            select(ReportStatusHistory.to_status).where(ReportStatusHistory.report_id == report.id)
        )
    ).scalars()
    assert [s.value for s in history][-1] == "verified"
    audit = await db_session.scalar(
        select(AuditLog).where(
            AuditLog.action == "report.verified", AuditLog.entity_id == str(report.id)
        )
    )
    assert audit is not None and audit.actor_user_id == officer.id
    assert audit.details is not None and audit.details["reason"] == REASON


async def test_reporter_sees_citizen_text_not_staff_reason(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    agency, _ = await create_agency(db_session)
    officer = await staff_in(db_session, agency)
    reporter = await create_user(db_session)
    report = await report_at(
        client, db_session, ReportStage.UNDER_VERIFICATION, agency, reporter=reporter
    )
    assert (await act(client, officer, report, "verify")).status_code == 200

    own = (
        await client.get(f"{WEB}/reports/{report.id}/history", headers=auth_headers(reporter))
    ).json()
    assert own[-1]["note"] == "Verified issue"
    assert own[-1]["reason"] is None and own[-1]["actorId"] is None
    staff = (
        await client.get(f"{WEB}/reports/{report.id}/history", headers=auth_headers(officer))
    ).json()
    assert staff[-1]["reason"] == REASON
    assert staff[-1]["actorId"] == str(officer.id)


async def test_reject_and_pickup(client: AsyncClient, db_session: AsyncSession) -> None:
    agency, _ = await create_agency(db_session)
    officer = await staff_in(db_session, agency)
    report = await report_at(client, db_session, ReportStage.REPORTED, agency)

    picked = await act(client, officer, report, "stage", toStage="Under verification")
    assert picked.status_code == 200, picked.text
    assert picked.json()["stageCode"] == "under_verification"
    rejected = await act(client, officer, report, "reject", version=picked.json()["version"])
    assert rejected.status_code == 200
    assert rejected.json()["state"] == "rejected"


# ----------------------------------------------------------------------------- concurrency


async def test_stale_version_is_409_and_changes_nothing(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    agency, _ = await create_agency(db_session)
    officer = await staff_in(db_session, agency)
    report = await report_at(client, db_session, ReportStage.UNDER_VERIFICATION, agency)

    response = await act(client, officer, report, "verify", version=report.version + 5)
    assert response.status_code == 409
    assert code(response) == "VERSION_CONFLICT"
    await db_session.refresh(report)
    assert report.stage is ReportStage.UNDER_VERIFICATION and report.version == 1


async def test_retry_key_replays_and_conflicts(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    agency, _ = await create_agency(db_session)
    officer = await staff_in(db_session, agency)
    report = await report_at(client, db_session, ReportStage.ASSIGNED, agency)

    first = await act(client, officer, report, "severity", severity="High", key="cmd-1")
    assert first.status_code == 200 and first.json()["version"] == 2
    # A network retry: same key, same body (and the now-stale version) -> same answer.
    again = await act(client, officer, report, "severity", version=1, severity="High", key="cmd-1")
    assert again.status_code == 200 and again.json()["version"] == 2
    events = await db_session.scalar(
        select(func.count()).select_from(ReportEvent).where(ReportEvent.request_key == "cmd-1")
    )
    assert events == 1
    # Same key, different body.
    other = await act(client, officer, report, "severity", version=2, severity="Low", key="cmd-1")
    assert other.status_code == 409 and code(other) == "IDEMPOTENCY_CONFLICT"
    # Header and body keys must agree.
    mismatch = await act(
        client,
        officer,
        report,
        "severity",
        version=2,
        severity="Low",
        key="cmd-2",
        headers={"Idempotency-Key": "cmd-3"},
    )
    assert mismatch.status_code == 422 and code(mismatch) == "IDEMPOTENCY_KEY_MISMATCH"


# ----------------------------------------------------------------------------- scope and roles


async def test_citizen_cannot_act(client: AsyncClient, db_session: AsyncSession) -> None:
    agency, _ = await create_agency(db_session)
    reporter = await create_user(db_session)
    report = await report_at(
        client, db_session, ReportStage.UNDER_VERIFICATION, agency, reporter=reporter
    )
    response = await act(client, reporter, report, "verify")
    assert response.status_code == 403 and code(response) == "INSUFFICIENT_PERMISSIONS"


async def test_other_agency_officer_gets_404(client: AsyncClient, db_session: AsyncSession) -> None:
    mine, _ = await create_agency(db_session)
    theirs, _ = await create_agency(db_session)
    outsider = await staff_in(db_session, theirs)
    report = await report_at(client, db_session, ReportStage.UNDER_VERIFICATION, mine)
    response = await act(client, outsider, report, "verify")
    assert response.status_code == 404 and code(response) == "REPORT_NOT_FOUND"


async def test_wrong_organization_header(client: AsyncClient, db_session: AsyncSession) -> None:
    mine, _ = await create_agency(db_session)
    other, _ = await create_agency(db_session)
    officer = await staff_in(db_session, mine)
    report = await report_at(client, db_session, ReportStage.UNDER_VERIFICATION, mine)

    forged = await act(
        client, officer, report, "verify", headers={"X-Organization-Id": str(other.id)}
    )
    assert forged.status_code == 403 and code(forged) == "ORGANIZATION_FORBIDDEN"

    # A real second membership narrows the scope away from this report.
    await add_membership(db_session, officer, other)
    narrowed = await act(
        client, officer, report, "verify", headers={"X-Organization-Id": str(other.id)}
    )
    assert narrowed.status_code == 404
    ok = await act(client, officer, report, "verify", headers={"X-Organization-Id": str(mine.id)})
    assert ok.status_code == 200


@pytest.mark.parametrize(
    "extra",
    [
        {"ownerId": "00000000-0000-0000-0000-000000000001"},
        {"organizationId": "00000000-0000-0000-0000-000000000001"},
        {"reason": LONG_TEXT},
        {"reason": "   "},
        {"version": 0},
        {"report_id": "x"},
    ],
)
async def test_bad_bodies_rejected(
    client: AsyncClient, db_session: AsyncSession, extra: dict[str, Any]
) -> None:
    agency, _ = await create_agency(db_session)
    officer = await staff_in(db_session, agency)
    report = await report_at(client, db_session, ReportStage.UNDER_VERIFICATION, agency)
    body = {"version": 1, "reason": REASON, **extra}
    response = await client.post(
        f"{WEB}/reports/{report.id}/actions/verify", json=body, headers=auth_headers(officer)
    )
    assert response.status_code == 422, response.text
    await db_session.refresh(report)
    assert report.version == 1


async def test_staff_cannot_verify_own_report(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    agency, _ = await create_agency(db_session)
    officer = await staff_in(db_session, agency)
    report = await report_at(
        client, db_session, ReportStage.UNDER_VERIFICATION, agency, reporter=officer
    )
    response = await act(client, officer, report, "verify")
    assert response.status_code == 403 and code(response) == "SELF_REVIEW_FORBIDDEN"


# ----------------------------------------------------------------------------- lifecycle gates


@pytest.mark.parametrize(
    ("start", "target"),
    [
        (ReportStage.CLOSED, "Reopened"),
        (ReportStage.DUPLICATE, "Under verification"),
        (ReportStage.IN_PROGRESS, "Transferred"),
        (ReportStage.IN_PROGRESS, "Expired"),
        (ReportStage.REPORTED, "Closed"),
        (ReportStage.UNDER_VERIFICATION, "Verified"),
        (ReportStage.ASSESSMENT_SCHEDULED, "prioritized"),
        (ReportStage.REPORTED, "Escalated"),
    ],
)
async def test_unapproved_transitions_are_409(
    client: AsyncClient, db_session: AsyncSession, start: ReportStage, target: str
) -> None:
    agency, _ = await create_agency(db_session)
    admin = await staff_in(db_session, agency, role="administrator")
    report = await report_at(client, db_session, start, agency)
    response = await act(client, admin, report, "stage", toStage=target)
    assert response.status_code == 409, response.text
    assert code(response) == "TRANSITION_NOT_APPROVED"


async def test_unknown_stage_is_422(client: AsyncClient, db_session: AsyncSession) -> None:
    agency, _ = await create_agency(db_session)
    officer = await staff_in(db_session, agency)
    report = await report_at(client, db_session, ReportStage.REPORTED, agency)
    response = await act(client, officer, report, "stage", toStage="Fixed")
    assert response.status_code == 422 and code(response) == "INVALID_STAGE"


async def test_routing_needs_supervisor(client: AsyncClient, db_session: AsyncSession) -> None:
    agency, _ = await create_agency(db_session)
    officer = await staff_in(db_session, agency)
    supervisor = await staff_in(db_session, agency, role="supervisor")
    report = await report_at(client, db_session, ReportStage.VERIFIED, agency)
    denied = await act(client, officer, report, "stage", toStage="Routed")
    assert denied.status_code == 403
    assert (await act(client, supervisor, report, "stage", toStage="Routed")).status_code == 200


async def test_resolution_needs_independent_reviewer(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    agency, _ = await create_agency(db_session)
    crew = await staff_in(db_session, agency)
    reviewer = await staff_in(db_session, agency)
    report = await report_at(client, db_session, ReportStage.IN_PROGRESS, agency)

    done = await act(client, crew, report, "stage", toStage="Repair completed")
    assert done.status_code == 200
    # Completion is not resolution: the mobile status stays in_progress.
    assert done.json()["resolvedAt"] is None
    self_check = await act(client, crew, report, "stage", version=2, toStage="Resolution verified")
    assert self_check.status_code == 403 and code(self_check) == "INDEPENDENT_REVIEW_REQUIRED"
    verified = await act(
        client, reviewer, report, "stage", version=2, toStage="Resolution verified"
    )
    assert verified.status_code == 200
    assert verified.json()["resolvedAt"] is not None
    mobile = await client.get(f"/api/v1/reports/{report.id}", headers=auth_headers(reviewer))
    assert mobile.json()["status"] == "resolved"


async def test_pause_and_resume(client: AsyncClient, db_session: AsyncSession) -> None:
    agency, _ = await create_agency(db_session)
    officer = await staff_in(db_session, agency)
    supervisor = await staff_in(db_session, agency, role="supervisor")
    report = await report_at(client, db_session, ReportStage.IN_PROGRESS, agency)

    paused = await act(client, officer, report, "stage", toStage="On hold")
    assert paused.status_code == 200 and paused.json()["stage"] == "On hold"
    mobile = await client.get(f"/api/v1/reports/{report.id}", headers=auth_headers(officer))
    assert mobile.json()["status"] == "in_progress"  # a pause keeps the legacy status

    assert (
        await act(client, officer, report, "stage", version=2, toStage="In progress")
    ).status_code == 403
    wrong = await act(client, supervisor, report, "stage", version=2, toStage="Assigned")
    assert wrong.status_code == 409
    resumed = await act(client, supervisor, report, "stage", version=2, toStage="In progress")
    assert resumed.status_code == 200 and resumed.json()["stageCode"] == "in_progress"


# ----------------------------------------------------------------------------- assessment


async def test_priority_moves_to_prioritized_and_override_needs_supervisor(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    agency, _ = await create_agency(db_session)
    officer = await staff_in(db_session, agency)
    supervisor = await staff_in(db_session, agency, role="supervisor")
    reporter = await create_user(db_session)
    report = await report_at(
        client, db_session, ReportStage.ASSESSMENT_SCHEDULED, agency, reporter=reporter
    )

    set_ = await act(client, officer, report, "priority", priority="Urgent")
    assert set_.status_code == 200
    body = set_.json()
    assert body["stage"] == "Prioritized"
    assert body["priority"] == {"label": "Urgent", "reason": REASON}
    mobile = await client.get(f"/api/v1/reports/{report.id}", headers=auth_headers(officer))
    assert mobile.json()["priority"] == "critical"
    assert mobile.json()["status"] == "verified"

    # The reporter sees the label but never the staff reason (web and mobile).
    own = (await client.get(f"{WEB}/reports/{report.id}", headers=auth_headers(reporter))).json()
    assert own["priority"] == {"label": "Urgent", "reason": None}
    own_mobile = await client.get(f"/api/v1/reports/{report.id}", headers=auth_headers(reporter))
    assert own_mobile.json()["priority_reason"] is None

    override = await act(client, officer, report, "priority", version=2, priority="Planned")
    assert override.status_code == 403
    ok = await act(client, supervisor, report, "priority", version=2, priority="Planned")
    assert ok.status_code == 200 and ok.json()["priority"]["label"] == "Planned"


async def test_severity_label_round_trip(client: AsyncClient, db_session: AsyncSession) -> None:
    agency, _ = await create_agency(db_session)
    officer = await staff_in(db_session, agency)
    report = await report_at(client, db_session, ReportStage.ACKNOWLEDGED, agency)
    response = await act(client, officer, report, "severity", severity="Critical")
    assert response.status_code == 200 and response.json()["severity"] == "Critical"
    bad = await act(client, officer, report, "severity", version=2, severity="critical")
    assert bad.status_code == 422
    intake = await report_at(client, db_session, ReportStage.REPORTED, agency)
    early = await act(client, officer, intake, "severity", severity="Low")
    assert early.status_code == 409


async def test_reclassify_to_another_rw_category(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    agency, _ = await create_agency(db_session)
    officer = await staff_in(db_session, agency)
    report = await report_at(client, db_session, ReportStage.UNDER_VERIFICATION, agency)
    response = await act(
        client, officer, report, "reclassify", categoryId="rw05", subtypeLabel="Flooded road"
    )
    assert response.status_code == 200, response.text
    assert response.json()["categoryId"] == "RW05"
    mobile = await client.get(f"/api/v1/reports/{report.id}", headers=auth_headers(officer))
    assert mobile.json()["category"]["code"] == "flooding"
    unknown = await act(client, officer, report, "reclassify", version=2, categoryId="RW99")
    assert unknown.status_code == 422 and code(unknown) == "INVALID_CATEGORY"


async def test_merge_duplicate(client: AsyncClient, db_session: AsyncSession) -> None:
    agency, _ = await create_agency(db_session)
    officer = await staff_in(db_session, agency)
    original = await report_at(client, db_session, ReportStage.VERIFIED, agency)
    dupe = await report_at(client, db_session, ReportStage.UNDER_VERIFICATION, agency)

    response = await act(client, officer, dupe, "merge", targetReportId=original.reference)
    assert response.status_code == 200, response.text
    assert response.json()["stage"] == "Duplicate"
    await db_session.refresh(dupe)
    assert dupe.duplicate_of_id == original.id
    mobile = await client.get(f"/api/v1/reports/{dupe.id}", headers=auth_headers(officer))
    assert mobile.json()["status"] == "duplicate"

    third = await report_at(client, db_session, ReportStage.REPORTED, agency)
    onto_closed = await act(client, officer, third, "merge", targetReportId=str(dupe.id))
    assert onto_closed.status_code == 422 and code(onto_closed) == "MERGE_TARGET_INVALID"
    onto_self = await act(client, officer, third, "merge", targetReportId=str(third.id))
    assert onto_self.status_code == 422


async def test_request_evidence_reaches_reporter(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    agency, _ = await create_agency(db_session)
    officer = await staff_in(db_session, agency)
    reporter = await create_user(db_session)
    report = await report_at(
        client, db_session, ReportStage.UNDER_VERIFICATION, agency, reporter=reporter
    )
    message = "Please add a photo that shows the whole pothole."
    response = await act(client, officer, report, "request-evidence", messageToReporter=message)
    assert response.status_code == 200 and response.json()["stage"] == "Under verification"
    own = (
        await client.get(f"{WEB}/reports/{report.id}/history", headers=auth_headers(reporter))
    ).json()
    assert own[-1]["action"] == "evidence_requested" and own[-1]["note"] == message
    too_long = await act(
        client, officer, report, "request-evidence", version=2, messageToReporter="y" * 501
    )
    assert too_long.status_code == 422


# ----------------------------------------------------------------------------- assignment


async def test_assignment_rules(client: AsyncClient, db_session: AsyncSession) -> None:
    agency, team = await create_agency(db_session)
    other, other_team = await create_agency(db_session)
    officer = await staff_in(db_session, agency)
    supervisor = await staff_in(db_session, agency, role="supervisor")
    report = await report_at(client, db_session, ReportStage.PRIORITIZED, agency)
    assert team is not None and other_team is not None

    denied = await act(client, officer, report, "assign", agencyId=str(agency.id))
    assert denied.status_code == 403
    cross = await act(client, supervisor, report, "assign", agencyId=str(other.id))
    assert cross.status_code == 403
    wrong_team = await act(
        client, supervisor, report, "assign", agencyId=str(agency.id), teamId=str(other_team.id)
    )
    assert wrong_team.status_code == 422 and code(wrong_team) == "INVALID_ASSIGNMENT"
    citizen = await create_user(db_session)
    not_staff = await act(
        client, supervisor, report, "assign", agencyId=str(agency.id), officerId=str(citizen.id)
    )
    assert not_staff.status_code == 422

    ok = await act(
        client,
        supervisor,
        report,
        "assign",
        agencyId=str(agency.id),
        teamId=str(team.id),
        officerId=str(officer.id),
    )
    assert ok.status_code == 200, ok.text
    assert ok.json()["stage"] == "Assigned"
    assert ok.json()["assignedAgency"]["id"] == str(agency.id)
    await db_session.refresh(report)
    assert report.assigned_officer_id == officer.id
    mobile = await client.get(f"/api/v1/reports/{report.id}", headers=auth_headers(officer))
    assert mobile.json()["status"] == "assigned"

    # Administrators may transfer to another agency (a hand over keeps the stage).
    admin = await create_user(db_session, roles=["administrator"])
    moved = await act(client, admin, report, "assign", version=2, agencyId=str(other.id))
    assert moved.status_code == 200 and moved.json()["stage"] == "Assigned"


# ----------------------------------------------------------------------------- mobile safety


async def test_mobile_only_sees_legacy_statuses_through_the_lifecycle(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    agency, _ = await create_agency(db_session)
    officer = await staff_in(db_session, agency)
    supervisor = await staff_in(db_session, agency, role="supervisor")
    reviewer = await staff_in(db_session, agency)
    report = await report_at(client, db_session, ReportStage.REPORTED, agency)
    steps: list[tuple[User, str, dict[str, Any]]] = [
        (officer, "stage", {"toStage": "Under verification"}),
        (officer, "verify", {}),
        (supervisor, "stage", {"toStage": "Routed"}),
        (officer, "stage", {"toStage": "Acknowledged"}),
        (officer, "stage", {"toStage": "Assessment scheduled"}),
        (officer, "severity", {"severity": "Moderate"}),
        (officer, "priority", {"priority": "Next available"}),
        (supervisor, "assign", {"agencyId": str(agency.id)}),
        (officer, "stage", {"toStage": "Repair scheduled"}),
        (officer, "stage", {"toStage": "In progress"}),
        (officer, "stage", {"toStage": "Escalated"}),
        (supervisor, "stage", {"toStage": "In progress"}),
        (officer, "stage", {"toStage": "Repair completed"}),
        (reviewer, "stage", {"toStage": "Resolution verified"}),
        (officer, "stage", {"toStage": "Closed"}),
    ]
    version = 1
    for user, action, fields in steps:
        response = await act(client, user, report, action, version=version, **fields)
        assert response.status_code == 200, (action, fields, response.text)
        version = response.json()["version"]
        mobile = await client.get(f"/api/v1/reports/{report.id}", headers=auth_headers(officer))
        assert mobile.json()["status"] in LEGACY_STATUSES
    assert version == len(steps) + 1
    assert mobile.json()["status"] == "closed"
    history = await client.get(
        f"/api/v1/reports/{report.id}/history", headers=auth_headers(officer)
    )
    assert {h["to_status"] for h in history.json()} <= set(LEGACY_STATUSES)
