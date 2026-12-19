"""Guard tests: object- and function-level authorisation, mass assignment and data
exposure (OWASP API1/API3/API5). These passed before the review and pin the behaviour."""

from __future__ import annotations

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from rh.seed import seed_categories, seed_rbac
from tests.factories import (
    add_membership,
    auth_headers,
    create_agency,
    create_report,
    create_user,
)

REPORT = {"category": "pothole", "location": {"latitude": 5.65, "longitude": -0.19}}
SENSITIVE = {
    "password",
    "password_hash",
    "code_hash",
    "token_hash",
    "trust_score",
    "totp_secret_encrypted",
    "totp_last_step",
}


@pytest.fixture(autouse=True)
async def _seed(db_session: AsyncSession) -> None:
    await seed_rbac(db_session)


def _keys(value: object) -> set[str]:
    if isinstance(value, dict):
        return set(value) | {k for v in value.values() for k in _keys(v)}
    if isinstance(value, list):
        return {k for v in value for k in _keys(v)}
    return set()


async def test_citizen_cannot_read_other_citizens_reports(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    owner = await create_user(db_session)
    other = await create_user(db_session)
    report = await create_report(db_session, reporter=owner)
    for ref in (str(report.id), report.reference, report.reference.lower()):
        for suffix in ("", "/history"):
            response = await client.get(
                f"/api/v1/reports/{ref}{suffix}", headers=auth_headers(other)
            )
            assert response.status_code == 404, (ref, suffix)
            assert response.json()["error"]["code"] == "REPORT_NOT_FOUND"
    mine = await client.get("/api/v1/reports/me", headers=auth_headers(other))
    assert mine.json()["total"] == 0
    staff_list = await client.get("/api/v1/reports", headers=auth_headers(other))
    assert staff_list.status_code == 403


async def test_officer_only_sees_own_agency_reports(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    agency_a, _ = await create_agency(db_session)
    agency_b, _ = await create_agency(db_session)
    officer = await create_user(db_session, roles=["authority_officer"])
    await add_membership(db_session, officer, agency_a)
    theirs = await create_report(db_session, assigned_agency_id=agency_b.id)
    unassigned = await create_report(db_session)
    ours = await create_report(db_session, assigned_agency_id=agency_a.id)

    for report in (theirs, unassigned):
        response = await client.get(f"/api/v1/reports/{report.id}", headers=auth_headers(officer))
        assert response.status_code == 404
    response = await client.get(f"/api/v1/reports/{ours.id}", headers=auth_headers(officer))
    assert response.status_code == 200
    listed = await client.get("/api/v1/reports", headers=auth_headers(officer))
    assert [item["id"] for item in listed.json()["items"]] == [str(ours.id)]


async def test_inactive_membership_grants_nothing(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    agency, _ = await create_agency(db_session)
    officer = await create_user(db_session, roles=["authority_officer"])
    await add_membership(db_session, officer, agency, is_active=False)
    report = await create_report(db_session, assigned_agency_id=agency.id)
    response = await client.get(f"/api/v1/reports/{report.id}", headers=auth_headers(officer))
    assert response.status_code == 404


async def test_report_create_ignores_privileged_fields(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    await seed_categories(db_session)
    citizen = await create_user(db_session)
    agency, _ = await create_agency(db_session)
    for field, value in (
        ("status", "resolved"),
        ("priority", "critical"),
        ("assigned_agency_id", str(agency.id)),
        ("reporter_id", str(citizen.id)),
        ("is_public", True),
    ):
        response = await client.post(
            "/api/v1/reports", json={**REPORT, field: value}, headers=auth_headers(citizen)
        )
        assert response.status_code == 422, field


async def test_idempotency_key_is_scoped_to_the_user(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    await seed_categories(db_session)
    alice = await create_user(db_session)
    mallory = await create_user(db_session)
    body = {**REPORT, "description": "alice's report", "client_request_id": "shared-key"}
    first = await client.post("/api/v1/reports", json=body, headers=auth_headers(alice))
    assert first.status_code == 201
    second = await client.post(
        "/api/v1/reports",
        json={**REPORT, "client_request_id": "shared-key"},
        headers=auth_headers(mallory),
    )
    assert second.status_code == 201  # a new report, not alice's
    assert second.json()["id"] != first.json()["id"]
    assert second.json()["description"] is None


@pytest.mark.parametrize("bad", ["NaN", "Infinity", "-Infinity"])
async def test_non_finite_coordinates_rejected(
    client: AsyncClient, db_session: AsyncSession, bad: str
) -> None:
    citizen = await create_user(db_session)
    location = '{"latitude": ' + bad + ', "longitude": -0.19}'
    raw = ('{"category": "pothole", "location": ' + location + "}").encode()
    response = await client.post(
        "/api/v1/reports",
        content=raw,
        headers={**auth_headers(citizen), "Content-Type": "application/json"},
    )
    assert response.status_code == 422


async def test_owner_view_hides_reporter_and_staff_view_has_no_pii(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    owner = await create_user(db_session, phone="+233241234500", full_name="Kofi Owner")
    admin = await create_user(db_session, roles=["administrator"])
    report = await create_report(db_session, reporter=owner)
    own = (await client.get(f"/api/v1/reports/{report.id}", headers=auth_headers(owner))).json()
    assert own["reporter_id"] is None
    staff = (await client.get(f"/api/v1/reports/{report.id}", headers=auth_headers(admin))).json()
    text = str(staff)
    assert "+233241234500" not in text and "Kofi" not in text


async def test_register_cannot_choose_roles_or_flags(client: AsyncClient) -> None:
    for extra in (
        {"roles": ["administrator"]},
        {"is_verified": True},
        {"is_active": True},
        {"trust_score": 100},
    ):
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "email": "x@example.com",
                "password": "correct horse battery",
                "full_name": "X",
                **extra,
            },
        )
        assert response.status_code == 422, extra


async def test_citizen_and_supervisor_cannot_use_admin_routes(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    target = await create_user(db_session)
    for role in ("citizen", "authority_officer", "supervisor"):
        actor = await create_user(db_session, roles=[role])
        headers = auth_headers(actor)
        calls = [
            client.get("/api/v1/users", headers=headers),
            client.get(f"/api/v1/users/{target.id}", headers=headers),
            client.get("/api/v1/roles", headers=headers),
            client.patch(f"/api/v1/users/{target.id}", json={"is_active": False}, headers=headers),
            client.put(
                f"/api/v1/users/{actor.id}/roles",
                json={"roles": ["administrator"]},
                headers=headers,
            ),
            client.post(
                "/api/v1/users",
                json={
                    "email": f"new-{role}@example.com",
                    "full_name": "N",
                    "password": "correct horse battery",
                    "roles": ["administrator"],
                },
                headers=headers,
            ),
        ]
        for call in calls:
            response = await call
            assert response.status_code == 403, (role, response.request.url)


async def test_user_search_wildcards_are_literal(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    admin = await create_user(db_session, roles=["administrator"])
    await create_user(db_session, full_name="Plain Name")
    for search in ("%", "_", "\\"):
        response = await client.get(
            "/api/v1/users", params={"search": search}, headers=auth_headers(admin)
        )
        assert response.status_code == 200
        assert response.json()["total"] == 0, search


async def test_user_payloads_never_include_secrets(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    admin = await create_user(db_session, roles=["administrator"], password="correct horse battery")
    responses = [
        await client.get("/api/v1/users/me", headers=auth_headers(admin)),
        await client.get("/api/v1/users", headers=auth_headers(admin)),
        await client.post(
            "/api/v1/auth/login",
            json={"identifier": admin.email, "password": "correct horse battery"},
        ),
    ]
    for response in responses:
        assert response.status_code == 200
        assert not (_keys(response.json()) & SENSITIVE)
