"""Backend vs web audit, work package 2: the web contract layer (``/api/v1/web``).

F-02 cursor envelope, F-03 camelCase, F-05 RW taxonomy, F-06 stages, decision 5
(409 on a reused key with a new body, web routes only) and decision 6
(``X-Organization-Id``). Request bodies replay what the web report form produces
(``apps/web/src/features/reporting/observation.ts`` + ``lib/persistence/drafts.ts``).
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select, text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.ext.asyncio import AsyncSession

from rh.core.config import Settings
from rh.modules.agencies.models import Agency
from rh.modules.reports.models import Report, ReportCategory, ReportEvent
from rh.modules.users.models import User
from rh.seed import seed_categories, seed_rbac
from tests.factories import (
    add_membership,
    auth_headers,
    create_agency,
    create_user,
    use_local_storage,
)
from tests.web_shapes import (
    LEGACY_STATUSES,
    WEB_CATEGORY_IDS,
    assert_envelope,
    assert_web_report,
)

WEB = "/api/v1/web"


@pytest.fixture(autouse=True)
async def _seed(app: FastAPI, db_session: AsyncSession, tmp_path: Path) -> None:
    await seed_rbac(db_session)
    await seed_categories(db_session)
    use_local_storage(app, tmp_path)


def web_form(**overrides: Any) -> dict[str, Any]:
    """The body the web report form produces for a pothole on Castle Road."""
    observed = (datetime.now(UTC) - timedelta(hours=2)).strftime("%Y-%m-%dT%H:%M")
    body: dict[str, Any] = {
        "categoryId": "RW01",
        "subtypeLabel": "Potholes",
        "description": "Pothole on Castle Road.",
        "location": {
            "latitude": 5.558,
            "longitude": -0.184,
            "accuracyMetres": 30,
            "source": "device",
        },
        "road": "Castle Road",
        "landmark": "",
        "region": "Greater Accra",
        "district": "",
        "observedAt": observed,
        "recurrence": "Unknown",
        "traffic": "Slower traffic",
        "obstruction": "",
        "matchDecision": "none",
        "evidenceIds": [],
    }
    body.update(overrides)
    return body


async def staff(db: AsyncSession, role: str = "authority_officer") -> tuple[User, Agency]:
    user = await create_user(db, roles=[role])
    agency, _ = await create_agency(db)
    await add_membership(db, user, agency)
    return user, agency


async def submit(client: AsyncClient, user: User, **overrides: Any) -> dict[str, Any]:
    response = await client.post(
        f"{WEB}/reports", json=web_form(**overrides), headers=auth_headers(user)
    )
    assert response.status_code == 201, response.text
    return response.json()


# ----------------------------------------------------------------------------- taxonomy


async def test_web_categories_are_rw01_to_rw22(client: AsyncClient) -> None:
    response = await client.get(f"{WEB}/categories")
    assert response.status_code == 200
    body = response.json()
    assert [c["id"] for c in body] == sorted(WEB_CATEGORY_IDS)
    rw01 = body[0]
    assert rw01 == {
        "id": "RW01",
        "title": "Road surface defects",
        "group": "Group A — Structural infrastructure",
        "requiresPhoto": False,
        "expiresAfterHours": None,
        "legacyCode": "pothole",
    }


async def test_mobile_categories_unchanged(client: AsyncClient) -> None:
    codes = [c["code"] for c in (await client.get("/api/v1/report-categories")).json()]
    assert codes == [
        "pothole",
        "traffic_signal",
        "obstruction",
        "accident",
        "flooding",
        "infrastructure",
        "pedestrian",
    ]


async def test_mobile_route_rejects_rw_codes(client: AsyncClient, db_session: AsyncSession) -> None:
    citizen = await create_user(db_session)
    response = await client.post(
        "/api/v1/reports",
        json={"category": "RW01", "location": {"latitude": 5.6, "longitude": -0.2}},
        headers=auth_headers(citizen),
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "INVALID_CATEGORY"


# ----------------------------------------------------------------------------- create


async def test_create_replays_web_form(client: AsyncClient, db_session: AsyncSession) -> None:
    citizen = await create_user(db_session)
    out = await submit(client, citizen)
    assert_web_report(out)
    assert out["categoryId"] == "RW01" and out["categoryTitle"] == "Road surface defects"
    assert out["stage"] == "Reported" and out["stageCode"] == "reported"
    assert out["state"] == "accepted"
    assert out["reporterId"] == str(citizen.id)
    assert out["location"]["source"] == "device"
    assert out["road"] == "Castle Road" and out["landmark"] is None
    assert out["traffic"] == "Slower traffic"
    assert out["source"] == "web"
    assert out["version"] == 1

    # The mobile view of the same report keeps the legacy contract.
    mobile = await client.get(f"/api/v1/reports/{out['id']}", headers=auth_headers(citizen))
    assert mobile.status_code == 200
    m = mobile.json()
    assert m["category"] == {"code": "pothole", "name": "Pothole"}
    assert m["status"] == "submitted"
    assert "stage" not in m and "categoryId" not in m


async def test_mobile_report_appears_with_rw_parent(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    citizen = await create_user(db_session)
    created = await client.post(
        "/api/v1/reports",
        json={"category": "flooding", "location": {"latitude": 5.6, "longitude": -0.2}},
        headers=auth_headers(citizen),
    )
    assert created.status_code == 201
    web = await client.get(f"{WEB}/reports/{created.json()['id']}", headers=auth_headers(citizen))
    assert web.json()["categoryId"] == "RW05"
    assert web.json()["observedAt"] == web.json()["acceptedAt"]  # no observation time given


@pytest.mark.parametrize(
    "overrides,code",
    [
        ({"categoryId": "RW99"}, "INVALID_CATEGORY"),
        ({"categoryId": "RW22", "description": ""}, "DESCRIPTION_REQUIRED"),
        ({"matchDecision": "confirm"}, "MATCH_REQUIRED"),
        ({"location": {"latitude": 51.5, "longitude": -0.12}}, "LOCATION_OUTSIDE_GHANA"),
        ({"observedAt": (datetime.now(UTC) - timedelta(days=45)).isoformat()}, "VALIDATION_ERROR"),
        ({"observedAt": (datetime.now(UTC) + timedelta(hours=1)).isoformat()}, "VALIDATION_ERROR"),
        ({"description": "x" * 2001}, "VALIDATION_ERROR"),
        ({"location": {"latitude": 5.6}}, "VALIDATION_ERROR"),
        ({"location": None}, "VALIDATION_ERROR"),
        ({"evidenceIds": [str(uuid.uuid4()) for _ in range(4)]}, "VALIDATION_ERROR"),
        ({"ownerId": "someone-else"}, "VALIDATION_ERROR"),
        ({"organizationId": "org-coastal"}, "VALIDATION_ERROR"),
        ({"category_id": "RW01"}, "VALIDATION_ERROR"),
        ({"severity": "High"}, "VALIDATION_ERROR"),
        (
            {"location": {"latitude": 5.6, "longitude": -0.2, "source": "satellite"}},
            "VALIDATION_ERROR",
        ),
    ],
)
async def test_create_rejects(
    client: AsyncClient, db_session: AsyncSession, overrides: dict[str, Any], code: str
) -> None:
    citizen = await create_user(db_session)
    response = await client.post(
        f"{WEB}/reports", json=web_form(**overrides), headers=auth_headers(citizen)
    )
    assert response.status_code == 422, response.text
    assert response.json()["error"]["code"] == code


async def test_forged_owner_never_used(client: AsyncClient, db_session: AsyncSession) -> None:
    """F-32: even if a client tried, ownership comes from the token only."""
    ama = await create_user(db_session)
    out = await submit(client, ama)
    report = await db_session.get(Report, uuid.UUID(out["id"]))
    assert report is not None and report.reporter_id == ama.id


async def test_description_up_to_2000(client: AsyncClient, db_session: AsyncSession) -> None:
    citizen = await create_user(db_session)
    out = await submit(client, citizen, description="d" * 2000)
    assert len(out["description"]) == 2000


async def test_staff_cannot_submit_as_citizen_without_permission(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    nobody = await create_user(db_session, roles=[])
    response = await client.post(f"{WEB}/reports", json=web_form(), headers=auth_headers(nobody))
    assert response.status_code == 403


# ----------------------------------------------------------------------------- idempotency


async def test_web_idempotency_same_body_200_new_body_409(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    citizen = await create_user(db_session)
    key = str(uuid.uuid4())
    headers = {**auth_headers(citizen), "Idempotency-Key": key}
    body = web_form()
    first = await client.post(f"{WEB}/reports", json=body, headers=headers)
    again = await client.post(f"{WEB}/reports", json=body, headers=headers)
    changed = await client.post(
        f"{WEB}/reports", json={**body, "description": "Different"}, headers=headers
    )
    in_body = await client.post(
        f"{WEB}/reports", json={**body, "clientRequestId": key}, headers=auth_headers(citizen)
    )
    assert first.status_code == 201
    assert again.status_code == 200 and again.json()["id"] == first.json()["id"]
    assert changed.status_code == 409
    assert changed.json()["error"]["code"] == "IDEMPOTENCY_CONFLICT"
    assert in_body.status_code == 200 and in_body.json()["id"] == first.json()["id"]
    count = (await db_session.scalars(select(Report).where(Report.reporter_id == citizen.id))).all()
    assert len(count) == 1


async def test_key_used_on_mobile_route_conflicts_on_web(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    citizen = await create_user(db_session)
    headers = {**auth_headers(citizen), "Idempotency-Key": "shared-key"}
    mobile = await client.post(
        "/api/v1/reports",
        json={"category": "pothole", "location": {"latitude": 5.6, "longitude": -0.2}},
        headers=headers,
    )
    web = await client.post(f"{WEB}/reports", json=web_form(), headers=headers)
    assert mobile.status_code == 201
    assert web.status_code == 409


# ----------------------------------------------------------------------------- listing


async def test_my_reports_envelope_and_cursor_paging(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    citizen = await create_user(db_session)
    other = await create_user(db_session)
    ids = [(await submit(client, citizen, description=f"r{i}"))["id"] for i in range(5)]
    await submit(client, other)

    seen: list[str] = []
    cursor = None
    pages = 0
    while True:
        params: dict[str, Any] = {"limit": 2}
        if cursor:
            params["cursor"] = cursor
        response = await client.get(
            f"{WEB}/reports/mine", params=params, headers=auth_headers(citizen)
        )
        assert response.status_code == 200, response.text
        body = response.json()
        assert_envelope(body)
        assert body["page"]["total"] == 5
        for item in body["data"]:
            assert_web_report(item)
        seen += [item["id"] for item in body["data"]]
        pages += 1
        cursor = body["page"]["nextCursor"]
        if cursor is None:
            break
    assert pages == 3
    # Tests share one transaction, so updatedAt ties and the id breaks them.
    assert sorted(seen) == sorted(ids) and len(set(seen)) == 5
    assert seen == sorted(seen, reverse=True)

    asc = await client.get(
        f"{WEB}/reports/mine",
        params={"sort": "updatedAt:asc", "limit": 100},
        headers=auth_headers(citizen),
    )
    assert [i["id"] for i in asc.json()["data"]] == list(reversed(seen))
    assert response.headers["x-correlation-id"] == body["meta"]["correlationId"]


@pytest.mark.parametrize(
    "params",
    [
        {"limit": 0},
        {"limit": 101},
        {"sort": "createdAt:desc"},
        {"cursor": "not-a-cursor"},
        {"cursor": "x" * 201},
        {"categoryId": "RW77"},
    ],
)
async def test_list_param_validation(
    client: AsyncClient, db_session: AsyncSession, params: dict[str, Any]
) -> None:
    citizen = await create_user(db_session)
    response = await client.get(f"{WEB}/reports/mine", params=params, headers=auth_headers(citizen))
    assert response.status_code == 422


async def test_cursor_for_other_sort_is_rejected(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    citizen = await create_user(db_session)
    for _ in range(3):
        await submit(client, citizen)
    first = await client.get(
        f"{WEB}/reports/mine", params={"limit": 1}, headers=auth_headers(citizen)
    )
    cursor = first.json()["page"]["nextCursor"]
    response = await client.get(
        f"{WEB}/reports/mine",
        params={"limit": 1, "cursor": cursor, "sort": "updatedAt:asc"},
        headers=auth_headers(citizen),
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "INVALID_CURSOR"


async def test_my_reports_filter_by_category(client: AsyncClient, db_session: AsyncSession) -> None:
    citizen = await create_user(db_session)
    await submit(client, citizen)
    await submit(client, citizen, categoryId="RW10", subtypeLabel="Streetlight outage")
    response = await client.get(
        f"{WEB}/reports/mine", params={"categoryId": "RW10"}, headers=auth_headers(citizen)
    )
    assert [i["categoryId"] for i in response.json()["data"]] == ["RW10"]


# ----------------------------------------------------------------------------- staff + org scope


async def _assigned_report(db: AsyncSession, citizen: User, agency: Agency) -> Report:
    from tests.factories import create_report

    category = await db.scalar(select(ReportCategory).where(ReportCategory.code == "pothole"))
    return await create_report(
        db, category=category, reporter=citizen, assigned_agency_id=agency.id
    )


async def test_staff_list_requires_staff(client: AsyncClient, db_session: AsyncSession) -> None:
    citizen = await create_user(db_session)
    response = await client.get(f"{WEB}/reports", headers=auth_headers(citizen))
    assert response.status_code == 403


async def test_staff_list_agency_scoped(client: AsyncClient, db_session: AsyncSession) -> None:
    citizen = await create_user(db_session)
    officer, agency = await staff(db_session)
    _, other_agency = await staff(db_session)
    mine = await _assigned_report(db_session, citizen, agency)
    await _assigned_report(db_session, citizen, other_agency)
    response = await client.get(f"{WEB}/reports", headers=auth_headers(officer))
    assert response.status_code == 200
    body = response.json()
    assert_envelope(body)
    assert [i["id"] for i in body["data"]] == [str(mine.id)]
    assert body["data"][0]["reporterId"] == str(citizen.id)  # staff view


async def test_organization_header_validated_every_time(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    citizen = await create_user(db_session)
    officer, agency = await staff(db_session)
    _, foreign = await staff(db_session)
    report = await _assigned_report(db_session, citizen, agency)
    await _assigned_report(db_session, citizen, foreign)

    def h(org: str) -> dict[str, str]:
        return {**auth_headers(officer), "X-Organization-Id": org}

    ok = await client.get(f"{WEB}/reports", headers=h(str(agency.id)))
    assert ok.status_code == 200 and [i["id"] for i in ok.json()["data"]] == [str(report.id)]
    for bad in (str(foreign.id), str(uuid.uuid4()), "org-coastal", "' OR 1=1 --"):
        denied = await client.get(f"{WEB}/reports", headers=h(bad))
        assert denied.status_code == 403, bad
        assert denied.json()["error"]["code"] == "ORGANIZATION_FORBIDDEN"
    # The membership is re-checked on every request: deactivate it and retry.
    from rh.modules.agencies.models import AgencyMembership

    membership = await db_session.scalar(
        select(AgencyMembership).where(AgencyMembership.user_id == officer.id)
    )
    assert membership is not None
    membership.is_active = False
    await db_session.flush()
    assert (await client.get(f"{WEB}/reports", headers=h(str(agency.id)))).status_code == 403


async def test_admin_with_organization_header_needs_membership(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    admin = await create_user(db_session, roles=["administrator"])
    agency, _ = await create_agency(db_session)
    response = await client.get(
        f"{WEB}/reports", headers={**auth_headers(admin), "X-Organization-Id": str(agency.id)}
    )
    assert response.status_code == 403
    unscoped = await client.get(f"{WEB}/reports", headers=auth_headers(admin))
    assert unscoped.status_code == 200


async def test_citizen_personal_scope_and_foreign_org(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    citizen = await create_user(db_session)
    agency, _ = await create_agency(db_session)
    out = await submit(client, citizen)
    personal = await client.get(
        f"{WEB}/reports/{out['id']}",
        headers={**auth_headers(citizen), "X-Organization-Id": "personal"},
    )
    assert personal.status_code == 200
    foreign = await client.get(
        f"{WEB}/reports/{out['id']}",
        headers={**auth_headers(citizen), "X-Organization-Id": str(agency.id)},
    )
    assert foreign.status_code == 403


async def test_staff_detail_outside_scoped_org_is_404(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    citizen = await create_user(db_session)
    officer, agency = await staff(db_session)
    second, _ = await create_agency(db_session)
    await add_membership(db_session, officer, second)
    report = await _assigned_report(db_session, citizen, agency)
    ok = await client.get(f"{WEB}/reports/{report.id}", headers=auth_headers(officer))
    assert ok.status_code == 200
    scoped = await client.get(
        f"{WEB}/reports/{report.id}",
        headers={**auth_headers(officer), "X-Organization-Id": str(second.id)},
    )
    assert scoped.status_code == 404


async def test_other_citizen_gets_404(client: AsyncClient, db_session: AsyncSession) -> None:
    ama, kofi = await create_user(db_session), await create_user(db_session)
    out = await submit(client, ama)
    for path in (f"{WEB}/reports/{out['id']}", f"{WEB}/reports/{out['id']}/history"):
        assert (await client.get(path, headers=auth_headers(kofi))).status_code == 404


async def test_bbox_limit_kept(client: AsyncClient, db_session: AsyncSession) -> None:
    admin = await create_user(db_session, roles=["administrator"])
    too_big = await client.get(
        f"{WEB}/reports", params={"bbox": "-3.5,4.5,8,11.5"}, headers=auth_headers(admin)
    )
    assert too_big.status_code == 422
    assert too_big.json()["error"]["code"] == "INVALID_BBOX"
    ghana = await client.get(
        f"{WEB}/reports", params={"bbox": "-3.5,4.5,1.5,11.5"}, headers=auth_headers(admin)
    )
    assert ghana.status_code == 200


async def test_staff_token_without_mfa_rejected(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    from tests.factories import access_token_for

    officer, _ = await staff(db_session)
    token = access_token_for(officer, mfa=False)
    response = await client.get(f"{WEB}/reports", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "MFA_REQUIRED"


# ----------------------------------------------------------------------------- history + stages


async def test_history_has_created_event(client: AsyncClient, db_session: AsyncSession) -> None:
    citizen = await create_user(db_session)
    out = await submit(client, citizen)
    response = await client.get(f"{WEB}/reports/{out['id']}/history", headers=auth_headers(citizen))
    assert response.status_code == 200
    (event,) = response.json()
    assert event["action"] == "created" and event["toStage"] == "Reported"
    assert event["actorId"] is None  # owner view


async def test_status_column_cannot_hold_a_stage(db_session: AsyncSession) -> None:
    """The CHECK constraint keeps new stage values out of the mobile-visible status."""
    citizen = await create_user(db_session)
    from tests.factories import create_report

    report = await create_report(db_session, reporter=citizen)
    with pytest.raises(DBAPIError):
        async with db_session.begin_nested():
            await db_session.execute(
                text("UPDATE reports SET status = 'acknowledged' WHERE id = :id"), {"id": report.id}
            )


async def test_mobile_routes_only_return_legacy_statuses(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    citizen = await create_user(db_session)
    await submit(client, citizen)
    body = (await client.get("/api/v1/reports/me", headers=auth_headers(citizen))).json()
    assert {item["status"] for item in body["items"]} <= LEGACY_STATUSES
    assert set(body) == {"items", "total", "page", "page_size"}


async def test_created_event_written_for_mobile_reports(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    citizen = await create_user(db_session)
    created = await client.post(
        "/api/v1/reports",
        json={"category": "pothole", "location": {"latitude": 5.6, "longitude": -0.2}},
        headers=auth_headers(citizen),
    )
    events = (
        await db_session.scalars(
            select(ReportEvent).where(ReportEvent.report_id == uuid.UUID(created.json()["id"]))
        )
    ).all()
    assert [e.action for e in events] == ["created"]


async def test_cursor_orders_by_updated_at(client: AsyncClient, db_session: AsyncSession) -> None:
    citizen = await create_user(db_session)
    ids = [(await submit(client, citizen))["id"] for _ in range(3)]
    base = datetime(2026, 12, 1, tzinfo=UTC)
    # Oldest update first in ``ids`` order, set explicitly (one transaction = one now()).
    for i, report_id in enumerate(ids):
        await db_session.execute(
            text("UPDATE reports SET updated_at = :t WHERE id = :id"),
            {"t": base + timedelta(hours=i), "id": uuid.UUID(report_id)},
        )
    order: list[str] = []
    cursor = None
    while True:
        params: dict[str, Any] = {"limit": 1, **({"cursor": cursor} if cursor else {})}
        page = (
            await client.get(f"{WEB}/reports/mine", params=params, headers=auth_headers(citizen))
        ).json()
        order += [i["id"] for i in page["data"]]
        cursor = page["page"]["nextCursor"]
        if not cursor:
            break
    assert order == list(reversed(ids))


async def test_cors_preflight_allows_organization_header(app: FastAPI, settings: Settings) -> None:
    origin = settings.cors_origins[0]
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        response = await c.options(
            f"{WEB}/reports",
            headers={
                "Origin": origin,
                "Access-Control-Request-Method": "GET",
                "Access-Control-Request-Headers": "authorization,x-organization-id",
            },
        )
    assert response.status_code == 200
    assert "x-organization-id" in response.headers["access-control-allow-headers"].lower()
