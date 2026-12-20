"""GET /api/v1/reports/me, /reports, /reports/{ref} and /reports/{ref}/history."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from rh.modules.reports.models import Report, ReportPriority, ReportStatus, ReportStatusHistory
from tests.factories import (
    add_membership,
    auth_headers,
    create_agency,
    create_category,
    create_report,
    create_user,
    use_local_storage,
)

T0 = datetime(2026, 12, 1, 9, 0, tzinfo=UTC)


@pytest.fixture(autouse=True)
def _storage(app: FastAPI, tmp_path: Path) -> None:
    use_local_storage(app, tmp_path)


async def _report(session: AsyncSession, **fields: object) -> Report:
    fields.setdefault("submitted_at", T0)
    return await create_report(session, **fields)  # type: ignore[arg-type]


# ----------------------------------------------------------------------------- /reports/me


async def test_my_reports_paginated_newest_first(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    citizen = await create_user(db_session)
    other = await create_user(db_session)
    mine = [
        await _report(db_session, reporter=citizen, submitted_at=T0 + timedelta(hours=i))
        for i in range(3)
    ]
    await _report(db_session, reporter=other)

    page1 = await client.get(
        "/api/v1/reports/me", params={"page_size": 2}, headers=auth_headers(citizen)
    )
    page2 = await client.get(
        "/api/v1/reports/me", params={"page_size": 2, "page": 2}, headers=auth_headers(citizen)
    )

    assert page1.status_code == 200
    body1, body2 = page1.json(), page2.json()
    assert body1["total"] == 3 and body1["page"] == 1 and body1["page_size"] == 2
    ids = [r["id"] for r in body1["items"]] + [r["id"] for r in body2["items"]]
    assert ids == [str(r.id) for r in reversed(mine)]
    assert all(r["reporter_id"] is None for r in body1["items"])


async def test_my_reports_status_filter(client: AsyncClient, db_session: AsyncSession) -> None:
    citizen = await create_user(db_session)
    await _report(db_session, reporter=citizen)
    resolved = await _report(db_session, reporter=citizen, status=ReportStatus.RESOLVED)

    response = await client.get(
        "/api/v1/reports/me", params={"status": "resolved"}, headers=auth_headers(citizen)
    )

    assert [r["id"] for r in response.json()["items"]] == [str(resolved.id)]
    bad = await client.get(
        "/api/v1/reports/me", params={"status": "nope"}, headers=auth_headers(citizen)
    )
    assert bad.status_code == 422


async def test_my_reports_requires_auth(client: AsyncClient) -> None:
    response = await client.get("/api/v1/reports/me")
    assert response.status_code == 401


# ----------------------------------------------------------------------------- /reports/{ref}


async def test_get_report_by_uuid_and_reference(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    citizen = await create_user(db_session)
    report = await _report(db_session, reporter=citizen, reference="RW-2026-000042")

    by_id = await client.get(f"/api/v1/reports/{report.id}", headers=auth_headers(citizen))
    by_ref = await client.get("/api/v1/reports/RW-2026-000042", headers=auth_headers(citizen))
    by_ref_lower = await client.get("/api/v1/reports/rw-2026-000042", headers=auth_headers(citizen))

    for response in (by_id, by_ref, by_ref_lower):
        assert response.status_code == 200, response.text
        assert response.json()["id"] == str(report.id)
        assert response.json()["reference"] == "RW-2026-000042"
        assert response.json()["reporter_id"] is None


async def test_other_citizen_gets_404(client: AsyncClient, db_session: AsyncSession) -> None:
    owner = await create_user(db_session)
    other = await create_user(db_session)
    report = await _report(db_session, reporter=owner, reference="RW-2026-000043")

    for ref in (str(report.id), report.reference):
        response = await client.get(f"/api/v1/reports/{ref}", headers=auth_headers(other))
        assert response.status_code == 404
        assert response.json()["error"]["code"] == "REPORT_NOT_FOUND"


@pytest.mark.parametrize("ref", ["not-a-ref", "RW-2026-12", "00000000-0000-0000-0000-000000000000"])
async def test_unknown_reference_is_404(
    client: AsyncClient, db_session: AsyncSession, ref: str
) -> None:
    citizen = await create_user(db_session)
    response = await client.get(f"/api/v1/reports/{ref}", headers=auth_headers(citizen))
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "REPORT_NOT_FOUND"


async def test_agency_staff_sees_only_their_agency_reports(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    citizen = await create_user(db_session)
    officer = await create_user(db_session, roles=["authority_officer"])
    agency_a, _ = await create_agency(db_session)
    agency_b, _ = await create_agency(db_session)
    await add_membership(db_session, officer, agency_a)
    ours = await _report(db_session, reporter=citizen, assigned_agency_id=agency_a.id)
    theirs = await _report(db_session, reporter=citizen, assigned_agency_id=agency_b.id)
    unassigned = await _report(db_session, reporter=citizen)

    ok = await client.get(f"/api/v1/reports/{ours.id}", headers=auth_headers(officer))
    assert ok.status_code == 200
    body = ok.json()
    assert body["reporter_id"] == str(citizen.id)  # staff view
    assert body["assigned_agency"] == {
        "id": str(agency_a.id),
        "code": agency_a.code,
        "name": agency_a.name,
    }
    for report in (theirs, unassigned):
        response = await client.get(f"/api/v1/reports/{report.id}", headers=auth_headers(officer))
        assert response.status_code == 404


async def test_inactive_membership_grants_nothing(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    officer = await create_user(db_session, roles=["authority_officer"])
    agency, _ = await create_agency(db_session)
    await add_membership(db_session, officer, agency, is_active=False)
    report = await _report(db_session, assigned_agency_id=agency.id)

    response = await client.get(f"/api/v1/reports/{report.id}", headers=auth_headers(officer))
    assert response.status_code == 404


async def test_admin_sees_any_report(client: AsyncClient, db_session: AsyncSession) -> None:
    admin = await create_user(db_session, roles=["administrator"])
    report = await _report(db_session, reporter=await create_user(db_session))
    response = await client.get(f"/api/v1/reports/{report.id}", headers=auth_headers(admin))
    assert response.status_code == 200
    assert response.json()["reporter_id"] is not None


# ----------------------------------------------------------------------------- staff list


async def test_staff_list_requires_staff_permission(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    citizen = await create_user(db_session)
    response = await client.get("/api/v1/reports", headers=auth_headers(citizen))
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "INSUFFICIENT_PERMISSIONS"
    assert (await client.get("/api/v1/reports")).status_code == 401


async def test_staff_list_is_agency_scoped(client: AsyncClient, db_session: AsyncSession) -> None:
    officer = await create_user(db_session, roles=["authority_officer"])
    loner = await create_user(db_session, roles=["authority_officer"])
    admin = await create_user(db_session, roles=["administrator"])
    agency_a, _ = await create_agency(db_session)
    agency_b, _ = await create_agency(db_session)
    await add_membership(db_session, officer, agency_a)
    a1 = await _report(db_session, assigned_agency_id=agency_a.id, submitted_at=T0)
    a2 = await _report(
        db_session, assigned_agency_id=agency_a.id, submitted_at=T0 + timedelta(hours=1)
    )
    b1 = await _report(db_session, assigned_agency_id=agency_b.id)
    unassigned = await _report(db_session)

    response = await client.get("/api/v1/reports", headers=auth_headers(officer))
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 2
    assert [r["id"] for r in body["items"]] == [str(a2.id), str(a1.id)]

    none = await client.get("/api/v1/reports", headers=auth_headers(loner))
    assert none.json() == {"items": [], "total": 0, "page": 1, "page_size": 20}

    everything = await client.get(
        "/api/v1/reports", params={"page_size": 100}, headers=auth_headers(admin)
    )
    ids = {r["id"] for r in everything.json()["items"]}
    assert {str(a1.id), str(a2.id), str(b1.id), str(unassigned.id)} <= ids


async def test_staff_list_bbox_filter(client: AsyncClient, db_session: AsyncSession) -> None:
    officer = await create_user(db_session, roles=["authority_officer"])
    agency, _ = await create_agency(db_session)
    await add_membership(db_session, officer, agency)
    legon = await _report(
        db_session, assigned_agency_id=agency.id, latitude=5.6505, longitude=-0.1962
    )
    kumasi = await _report(
        db_session, assigned_agency_id=agency.id, latitude=6.6885, longitude=-1.6244
    )

    accra_box = "-0.30,5.50,-0.05,5.75"
    response = await client.get(
        "/api/v1/reports", params={"bbox": accra_box}, headers=auth_headers(officer)
    )
    assert response.status_code == 200, response.text
    assert [r["id"] for r in response.json()["items"]] == [str(legon.id)]

    ghana_box = "-3.5,4.5,1.5,11.5"
    response = await client.get(
        "/api/v1/reports", params={"bbox": ghana_box}, headers=auth_headers(officer)
    )
    assert {r["id"] for r in response.json()["items"]} == {str(legon.id), str(kumasi.id)}


@pytest.mark.parametrize(
    "bbox",
    [
        "1,2,3",
        "a,b,c,d",
        "-0.05,5.5,-0.3,5.75",
        "-200,5,0,6",
        "0,5,1,95",
        "nan,5,1,6",
        "-180,-90,180,90",  # D-11: whole world
        "-5,0,6,6",  # 11 degrees wide
    ],
)
async def test_staff_list_invalid_bbox(
    client: AsyncClient, db_session: AsyncSession, bbox: str
) -> None:
    admin = await create_user(db_session, roles=["administrator"])
    response = await client.get(
        "/api/v1/reports", params={"bbox": bbox}, headers=auth_headers(admin)
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "INVALID_BBOX"


async def test_staff_list_filters(client: AsyncClient, db_session: AsyncSession) -> None:
    officer = await create_user(db_session, roles=["supervisor"])
    agency, _ = await create_agency(db_session)
    await add_membership(db_session, officer, agency)
    pothole = await create_category(db_session, code="t-pothole")
    large = await create_category(db_session, code="t-pothole.large", parent=pothole)
    flood = await create_category(db_session, code="t-flooding")
    r1 = await _report(
        db_session,
        category=pothole,
        subcategory_id=large.id,
        priority=ReportPriority.HIGH,
        assigned_agency_id=agency.id,
        submitted_at=T0,
    )
    r2 = await _report(
        db_session,
        category=flood,
        priority=ReportPriority.LOW,
        status=ReportStatus.VERIFIED,
        assigned_agency_id=agency.id,
        submitted_at=T0 + timedelta(days=2),
    )
    headers = auth_headers(officer)

    async def ids(**params: str) -> list[str]:
        response = await client.get("/api/v1/reports", params=params, headers=headers)
        assert response.status_code == 200, response.text
        return [r["id"] for r in response.json()["items"]]

    assert await ids(category="t-pothole") == [str(r1.id)]
    assert await ids(category="t-pothole.large") == [str(r1.id)]
    assert await ids(category="T-FLOODING") == [str(r2.id)]
    assert await ids(priority="low") == [str(r2.id)]
    assert await ids(status="verified") == [str(r2.id)]
    assert await ids(submitted_from=(T0 + timedelta(days=1)).isoformat()) == [str(r2.id)]
    assert await ids(submitted_to=(T0 + timedelta(days=1)).isoformat()) == [str(r1.id)]
    assert await ids(category="unknown") == []


# ----------------------------------------------------------------------------- history


async def test_history_visibility(client: AsyncClient, db_session: AsyncSession) -> None:
    citizen = await create_user(db_session)
    other = await create_user(db_session)
    officer = await create_user(db_session, roles=["authority_officer"])
    agency, _ = await create_agency(db_session)
    await add_membership(db_session, officer, agency)
    report = await _report(db_session, reporter=citizen, assigned_agency_id=agency.id)
    db_session.add_all(
        [
            ReportStatusHistory(
                report_id=report.id,
                from_status=None,
                to_status=ReportStatus.SUBMITTED,
                changed_by_id=citizen.id,
                created_at=T0,
            ),
            ReportStatusHistory(
                report_id=report.id,
                from_status=ReportStatus.SUBMITTED,
                to_status=ReportStatus.UNDER_REVIEW,
                changed_by_id=officer.id,
                note="Looking into it",
                created_at=T0 + timedelta(hours=1),
            ),
        ]
    )
    await db_session.flush()
    url = f"/api/v1/reports/{report.reference}/history"

    owner_view = await client.get(url, headers=auth_headers(citizen))
    assert owner_view.status_code == 200
    rows = owner_view.json()
    assert [(r["from_status"], r["to_status"]) for r in rows] == [
        (None, "submitted"),
        ("submitted", "under_review"),
    ]
    assert rows[1]["note"] == "Looking into it"
    assert all(r["changed_by_id"] is None for r in rows)

    staff_view = await client.get(url, headers=auth_headers(officer))
    assert staff_view.json()[1]["changed_by_id"] == str(officer.id)

    hidden = await client.get(url, headers=auth_headers(other))
    assert hidden.status_code == 404
    assert hidden.json()["error"]["code"] == "REPORT_NOT_FOUND"


async def test_history_after_create(client: AsyncClient, db_session: AsyncSession) -> None:
    from rh.seed import seed_categories

    await seed_categories(db_session)
    citizen = await create_user(db_session)
    created = await client.post(
        "/api/v1/reports",
        json={"category": "pothole", "location": {"latitude": 5.65, "longitude": -0.19}},
        headers=auth_headers(citizen),
    )
    assert created.status_code == 201
    response = await client.get(
        f"/api/v1/reports/{created.json()['id']}/history", headers=auth_headers(citizen)
    )
    assert [(r["from_status"], r["to_status"]) for r in response.json()] == [(None, "submitted")]
