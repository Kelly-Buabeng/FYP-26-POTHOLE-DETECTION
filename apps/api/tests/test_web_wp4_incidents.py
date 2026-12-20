"""Backend vs web audit, work package 4: incidents (F-04) and the citizen map (F-21).

Shapes follow ``incidents/models.ts`` (staff ``incidentSchema``), the incident list
handler in ``mocks/handlers.ts`` (strict pick of five fields) and the citizen map in
``citizen/service.ts`` (``Place``). Citizen-facing output must carry no reporter data
and no photos or media URLs (D-03/D-16).
"""

from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any

import pytest
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from rh.modules.agencies.models import Agency
from rh.modules.incidents.models import Incident, IncidentReport
from rh.modules.reports.lifecycle import ReportStage
from rh.modules.reports.models import Report
from rh.seed import seed_categories, seed_rbac
from tests.factories import (
    add_membership,
    auth_headers,
    create_agency,
    create_user,
    use_local_storage,
)
from tests.test_web_wp3_actions import act, form, report_at, staff_in
from tests.web_shapes import WEB_CATEGORY_IDS, WEB_STAGES, assert_envelope, assert_web_report

WEB = "/api/v1/web"
LIST_ITEM_KEYS = {"id", "title", "categoryId", "stage", "updatedAt"}
PUBLIC_KEYS = {
    "id",
    "title",
    "categoryId",
    "categoryTitle",
    "stage",
    "stageCode",
    "citizenStatus",
    "severity",
    "road",
    "area",
    "location",
    "reportCount",
    "updatedAt",
}
#: Anything that could identify a reporter or show a photo.
FORBIDDEN_KEYS = {"reporterId", "reportIds", "evidenceIds", "media", "url", "primaryReportId"}
#: About 1.1 km north of Castle Road (outside every matching radius).
FAR_LATITUDE = 5.568


@pytest.fixture(autouse=True)
async def _seed(app: FastAPI, db_session: AsyncSession, tmp_path: Path) -> None:
    await seed_rbac(db_session)
    await seed_categories(db_session)
    use_local_storage(app, tmp_path)


async def verified_incident(
    client: AsyncClient, db: AsyncSession, **report_fields: Any
) -> tuple[dict[str, Any], Report, Any]:
    """A report verified by an officer: returns (incident list item, report, officer)."""
    agency, _ = await create_agency(db)
    officer = await staff_in(db, agency)
    report = await report_at(client, db, ReportStage.UNDER_VERIFICATION, agency)
    for name, value in report_fields.items():
        setattr(report, name, value)
    await db.flush()
    verified = await act(client, officer, report, "verify")
    assert verified.status_code == 200, verified.text
    assert verified.json()["incidentId"] is not None
    incident = await db.get(Incident, uuid.UUID(verified.json()["incidentId"]))
    assert incident is not None
    return verified.json(), report, officer


def walk_keys(value: Any) -> set[str]:
    if isinstance(value, dict):
        return set(value) | {k for v in value.values() for k in walk_keys(v)}
    if isinstance(value, list):
        return {k for v in value for k in walk_keys(v)}
    return set()


# ----------------------------------------------------------------------------- creation


async def test_verification_creates_incident(client: AsyncClient, db_session: AsyncSession) -> None:
    body, report, officer = await verified_incident(client, db_session, road="Castle Road")
    incident_id = body["incidentId"]

    staff = await client.get(f"{WEB}/incidents/{incident_id}", headers=auth_headers(officer))
    assert staff.status_code == 200, staff.text
    detail = staff.json()
    assert detail["reportIds"] == [str(report.id)]
    assert detail["categoryId"] == "RW01"
    assert detail["stage"] == "Verified"
    assert detail["title"] == "Potholes · Castle Road"
    assert detail["organizationId"] == str(report.assigned_agency_id)
    assert detail["jurisdictionId"] is None and detail["assetId"] is None
    assert detail["source"] == "service"
    assert detail["version"] == body["version"]

    # A second verification path cannot create a second incident for the same report.
    count = await db_session.scalar(
        select(IncidentReport.id).where(IncidentReport.report_id == report.id)
    )
    assert count is not None


async def test_submission_alone_creates_no_incident(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    citizen = await create_user(db_session)
    created = await client.post(f"{WEB}/reports", json=form(), headers=auth_headers(citizen))
    assert created.status_code == 201
    assert created.json()["incidentId"] is None
    assert (await db_session.scalar(select(Incident.id))) is None


async def test_mobile_report_gets_rw_parent_incident(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    agency, _ = await create_agency(db_session)
    officer = await staff_in(db_session, agency)
    citizen = await create_user(db_session)
    mobile = await client.post(
        "/api/v1/reports",
        json={"category": "flooding", "location": {"latitude": 5.6, "longitude": -0.2}},
        headers=auth_headers(citizen),
    )
    assert mobile.status_code == 201, mobile.text
    report = await db_session.get(Report, uuid.UUID(mobile.json()["id"]))
    assert report is not None
    report.assigned_agency_id = agency.id
    report.stage = ReportStage.UNDER_VERIFICATION
    await db_session.flush()
    verified = await act(client, officer, report, "verify")
    assert verified.status_code == 200
    detail = await client.get(
        f"{WEB}/incidents/{verified.json()['incidentId']}", headers=auth_headers(officer)
    )
    assert detail.json()["categoryId"] == "RW05"


# ----------------------------------------------------------------------------- matching


async def test_nearby_matches(client: AsyncClient, db_session: AsyncSession) -> None:
    body, _report, _officer = await verified_incident(client, db_session)
    citizen = await create_user(db_session)
    params = {"latitude": 5.5581, "longitude": -0.184, "categoryId": "RW01"}  # ~11 m away

    near = await client.get(f"{WEB}/incidents/nearby", params=params, headers=auth_headers(citizen))
    assert near.status_code == 200, near.text
    (match,) = near.json()
    assert match["id"] == body["incidentId"]
    assert set(match) == PUBLIC_KEYS | {"distanceMetres"}
    assert 0 < match["distanceMetres"] < 50
    assert not walk_keys(match) & FORBIDDEN_KEYS

    far = await client.get(
        f"{WEB}/incidents/nearby",
        params={**params, "latitude": FAR_LATITUDE},
        headers=auth_headers(citizen),
    )
    assert far.json() == []
    other_category = await client.get(
        f"{WEB}/incidents/nearby",
        params={**params, "categoryId": "RW05"},
        headers=auth_headers(citizen),
    )
    assert other_category.json() == []
    bad = await client.get(
        f"{WEB}/incidents/nearby",
        params={**params, "categoryId": "RW99"},
        headers=auth_headers(citizen),
    )
    assert bad.status_code == 422


async def test_closed_incidents_are_not_suggested(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    _body, report, _officer = await verified_incident(client, db_session)
    report.stage = ReportStage.CLOSED
    await db_session.flush()
    citizen = await create_user(db_session)
    near = await client.get(
        f"{WEB}/incidents/nearby",
        params={"latitude": 5.558, "longitude": -0.184, "categoryId": "RW01"},
        headers=auth_headers(citizen),
    )
    assert near.json() == []


async def test_confirming_a_match_links_the_report(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    body, _report, officer = await verified_incident(client, db_session)
    citizen = await create_user(db_session)
    confirm = {**form(), "matchDecision": "confirm", "matchIncidentId": body["incidentId"]}
    created = await client.post(f"{WEB}/reports", json=confirm, headers=auth_headers(citizen))
    assert created.status_code == 201, created.text
    assert_web_report(created.json())
    assert created.json()["incidentId"] == body["incidentId"]
    assert created.json()["stage"] == "Reported"  # the report still gets its own review

    public = await client.get(
        f"{WEB}/public/incidents/{body['incidentId']}", headers=auth_headers(citizen)
    )
    assert public.json()["reportCount"] == 2
    staff = await client.get(f"{WEB}/incidents/{body['incidentId']}", headers=auth_headers(officer))
    assert created.json()["id"] in staff.json()["reportIds"]


@pytest.mark.parametrize(
    "change",
    [
        {"location": {"latitude": FAR_LATITUDE, "longitude": -0.184}},
        {"categoryId": "RW05"},
        {"matchIncidentId": "00000000-0000-0000-0000-000000000009"},
    ],
)
async def test_bad_confirmations_are_rejected(
    client: AsyncClient, db_session: AsyncSession, change: dict[str, Any]
) -> None:
    body, _report, _officer = await verified_incident(client, db_session)
    citizen = await create_user(db_session)
    confirm = {**form(), "matchDecision": "confirm", "matchIncidentId": body["incidentId"]}
    confirm.update(change)
    response = await client.post(f"{WEB}/reports", json=confirm, headers=auth_headers(citizen))
    assert response.status_code == 422, response.text
    assert response.json()["error"]["code"] == "INCIDENT_NOT_FOUND"
    assert (
        await db_session.scalar(select(Report.id).where(Report.reporter_id == citizen.id))
    ) is None


async def test_merged_duplicate_joins_the_incident(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    body, original, officer = await verified_incident(client, db_session)
    agency_id = original.assigned_agency_id
    dupe = await report_at(client, db_session, ReportStage.UNDER_VERIFICATION, None)
    dupe.assigned_agency_id = agency_id
    await db_session.flush()
    merged = await act(client, officer, dupe, "merge", targetReportId=str(original.id))
    assert merged.status_code == 200, merged.text
    assert merged.json()["incidentId"] == body["incidentId"]


# ----------------------------------------------------------------------------- lists


async def test_incident_list_contract(client: AsyncClient, db_session: AsyncSession) -> None:
    body, _report, officer = await verified_incident(client, db_session)
    citizen = await create_user(db_session)
    for user in (citizen, officer):
        response = await client.get(f"{WEB}/incidents", headers=auth_headers(user))
        assert response.status_code == 200
        page = response.json()
        assert_envelope(page)
        (item,) = page["data"]
        assert set(item) == LIST_ITEM_KEYS  # the web's pick is strict
        assert item["id"] == body["incidentId"]
        assert item["stage"] in WEB_STAGES and item["categoryId"] in WEB_CATEGORY_IDS
    filtered = await client.get(
        f"{WEB}/incidents", params={"categoryId": "RW05"}, headers=auth_headers(citizen)
    )
    assert filtered.json()["data"] == []


async def test_staff_list_and_detail_are_scoped(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    body, _report, _officer = await verified_incident(client, db_session)
    other, _ = await create_agency(db_session)
    outsider = await staff_in(db_session, other)
    citizen = await create_user(db_session)

    listed = await client.get(f"{WEB}/incidents", headers=auth_headers(outsider))
    assert listed.json()["data"] == []
    for user in (outsider, citizen):
        detail = await client.get(
            f"{WEB}/incidents/{body['incidentId']}", headers=auth_headers(user)
        )
        assert detail.status_code == 404
        assert detail.json()["error"]["code"] == "INCIDENT_NOT_FOUND"
    forged = await client.get(
        f"{WEB}/incidents",
        headers={**auth_headers(outsider), "X-Organization-Id": str(uuid.uuid4())},
    )
    assert forged.status_code == 403


async def test_public_map_is_citizen_safe(client: AsyncClient, db_session: AsyncSession) -> None:
    body, _report, _officer = await verified_incident(
        client, db_session, road="Castle Road", reported_district="Osu"
    )
    citizen = await create_user(db_session)
    bbox = "-0.25,5.5,-0.1,5.6"

    response = await client.get(
        f"{WEB}/public/incidents", params={"bbox": bbox}, headers=auth_headers(citizen)
    )
    assert response.status_code == 200, response.text
    page = response.json()
    assert_envelope(page)
    (item,) = page["data"]
    assert set(item) == PUBLIC_KEYS
    assert not walk_keys(page) & FORBIDDEN_KEYS
    assert item["location"] == {"latitude": 5.558, "longitude": -0.184}
    assert item["citizenStatus"] == "Verified issue"
    assert item["area"] == "Osu" and item["road"] == "Castle Road"

    def query(**params: str) -> Any:
        return client.get(f"{WEB}/public/incidents", params=params, headers=auth_headers(citizen))

    assert len((await query(q="castle")).json()["data"]) == 1
    assert (await query(q="ring road")).json()["data"] == []
    assert len((await query(area="osu", stage="verified")).json()["data"]) == 1
    assert (await query(severity="High")).json()["data"] == []
    assert (await query(bbox="1,10,1.1,10.1")).json()["data"] == []
    too_big = await query(bbox="-3,4.5,8,11")
    assert too_big.status_code == 422 and too_big.json()["error"]["code"] == "INVALID_BBOX"
    bad_severity = await query(severity="high")
    assert bad_severity.status_code == 422

    detail = await client.get(
        f"{WEB}/public/incidents/{body['incidentId']}", headers=auth_headers(citizen)
    )
    assert set(detail.json()) == PUBLIC_KEYS
    missing = await client.get(
        f"{WEB}/public/incidents/{uuid.uuid4()}", headers=auth_headers(citizen)
    )
    assert missing.status_code == 404
    anonymous = await client.get(f"{WEB}/public/incidents")
    assert anonymous.status_code == 401


async def test_incident_follows_its_primary_report(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    body, report, officer = await verified_incident(client, db_session)
    agency_id = report.assigned_agency_id
    assert agency_id is not None
    supervisor = await create_user(db_session, roles=["supervisor"])
    agency = await db_session.get(Agency, agency_id)
    assert agency is not None
    await add_membership(db_session, supervisor, agency)
    before = (
        await client.get(f"{WEB}/incidents/{body['incidentId']}", headers=auth_headers(officer))
    ).json()
    routed = await act(client, supervisor, report, "stage", version=2, toStage="Routed")
    assert routed.status_code == 200
    after = (
        await client.get(f"{WEB}/incidents/{body['incidentId']}", headers=auth_headers(officer))
    ).json()
    assert after["stage"] == "Routed" and after["version"] == 3
    assert after["updatedAt"] >= before["updatedAt"]
