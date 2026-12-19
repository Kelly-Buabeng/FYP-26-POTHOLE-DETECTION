"""Administrator user endpoints and GET /roles."""

from __future__ import annotations

import uuid
from typing import Any

import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from rh.modules.audit.models import AuditLog
from rh.modules.auth.models import RefreshToken
from rh.modules.users.models import User
from tests.factories import auth_headers, create_agency, create_user

PASSWORD = "correct horse battery"


@pytest.fixture
async def admin(db_session: AsyncSession) -> User:
    return await create_user(db_session, roles=["administrator"], full_name="Admin Person")


async def _audit(session: AsyncSession, action: str) -> list[AuditLog]:
    return list((await session.scalars(select(AuditLog).where(AuditLog.action == action))).all())


def _staff_body(**overrides: Any) -> dict[str, Any]:
    body: dict[str, Any] = {
        "email": "Officer.One@Example.com",
        "full_name": "Officer One",
        "password": PASSWORD,
        "roles": ["authority_officer"],
    }
    body.update(overrides)
    return body


# ----------------------------------------------------------------------------- access control


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("GET", "/api/v1/users"),
        ("POST", "/api/v1/users"),
        ("GET", "/api/v1/users/{id}"),
        ("PATCH", "/api/v1/users/{id}"),
        ("PUT", "/api/v1/users/{id}/roles"),
        ("GET", "/api/v1/roles"),
    ],
)
@pytest.mark.parametrize("role", [None, "citizen", "authority_officer", "supervisor"])
async def test_admin_endpoints_are_protected(
    client: AsyncClient, db_session: AsyncSession, method: str, path: str, role: str | None
) -> None:
    target = await create_user(db_session)
    headers = auth_headers(await create_user(db_session, roles=[role])) if role else {}
    body: dict[str, Any] | None = None
    if method == "POST":
        body = _staff_body()
    elif method == "PATCH":
        body = {"is_active": False}
    elif method == "PUT":
        body = {"roles": ["administrator"]}
    response = await client.request(method, path.format(id=target.id), headers=headers, json=body)
    expected = (401, "NOT_AUTHENTICATED") if role is None else (403, "INSUFFICIENT_PERMISSIONS")
    assert (response.status_code, response.json()["error"]["code"]) == expected
    assert target.is_active
    assert target.role_codes == {"citizen"}


# ----------------------------------------------------------------------------- list / get


async def test_list_users_filters_and_pagination(
    client: AsyncClient, db_session: AsyncSession, admin: User
) -> None:
    await create_user(db_session, roles=["citizen"], full_name="Yaw Boateng", phone="+233241000010")
    await create_user(db_session, roles=["supervisor"], full_name="Abena Sup")
    await create_user(db_session, roles=["citizen"], full_name="Inactive Kwame", is_active=False)
    headers = auth_headers(admin)

    all_users = await client.get("/api/v1/users", headers=headers)
    assert all_users.status_code == 200
    data = all_users.json()
    assert data["total"] == 4
    assert data["page"] == 1 and data["page_size"] == 20
    assert all("password_hash" not in u for u in data["items"])

    async def names(**params: Any) -> set[str]:
        response = await client.get("/api/v1/users", headers=headers, params=params)
        assert response.status_code == 200, response.text
        return {u["full_name"] for u in response.json()["items"]}

    assert await names(role="citizen") == {"Yaw Boateng", "Inactive Kwame"}
    assert await names(role="citizen", is_active="true") == {"Yaw Boateng"}
    assert await names(is_active="false") == {"Inactive Kwame"}
    assert await names(search="boat") == {"Yaw Boateng"}
    assert await names(search="241000010") == {"Yaw Boateng"}
    assert await names(search="%") == set()  # LIKE wildcards are escaped

    page = await client.get("/api/v1/users", headers=headers, params={"page_size": 3, "page": 2})
    assert page.json()["total"] == 4
    assert len(page.json()["items"]) == 1

    bad = await client.get("/api/v1/users", headers=headers, params={"role": "king"})
    assert bad.status_code == 422


async def test_read_all_without_manage(client: AsyncClient, db_session: AsyncSession) -> None:
    """``users:read_all`` alone allows reading but not managing."""
    from rh.modules.users.models import Permission, Role
    from rh.seed import seed_rbac

    await seed_rbac(db_session)

    perm = await db_session.scalar(select(Permission).where(Permission.code == "users:read_all"))
    auditor_role = Role(code="test_auditor", name="Auditor", permissions=[perm])
    db_session.add(auditor_role)
    await db_session.flush()
    auditor = await create_user(db_session, roles=["test_auditor"])
    headers = auth_headers(auditor)
    assert (await client.get("/api/v1/users", headers=headers)).status_code == 200
    assert (await client.get("/api/v1/roles", headers=headers)).status_code == 200
    created = await client.post("/api/v1/users", headers=headers, json=_staff_body())
    assert created.status_code == 403


async def test_get_user(client: AsyncClient, db_session: AsyncSession, admin: User) -> None:
    target = await create_user(db_session, full_name="Target")
    response = await client.get(f"/api/v1/users/{target.id}", headers=auth_headers(admin))
    assert response.status_code == 200
    assert response.json()["full_name"] == "Target"

    missing = await client.get(f"/api/v1/users/{uuid.uuid4()}", headers=auth_headers(admin))
    assert missing.status_code == 404
    assert missing.json()["error"]["code"] == "NOT_FOUND"
    bad_id = await client.get("/api/v1/users/not-a-uuid", headers=auth_headers(admin))
    assert bad_id.status_code == 422


# ----------------------------------------------------------------------------- create


async def test_create_staff_user_with_membership(
    client: AsyncClient, db_session: AsyncSession, admin: User
) -> None:
    agency, team = await create_agency(db_session)
    assert team is not None
    body = _staff_body(
        roles=["supervisor", "authority_officer"],
        phone="+233241000020",
        membership={"agency_id": str(agency.id), "team_id": str(team.id), "position": "manager"},
    )
    response = await client.post("/api/v1/users", headers=auth_headers(admin), json=body)
    assert response.status_code == 201, response.text
    data = response.json()
    assert data["email"] == "officer.one@example.com"
    assert data["roles"] == ["authority_officer", "supervisor"]
    assert data["is_verified"] is True
    assert data["memberships"][0]["agency_id"] == str(agency.id)
    assert data["memberships"][0]["team_name"] == "Roads"
    assert data["memberships"][0]["position"] == "manager"

    [entry] = await _audit(db_session, "user.created")
    assert entry.actor_user_id == admin.id
    assert entry.entity_id == data["id"]

    login = await client.post(
        "/api/v1/auth/login",
        json={"identifier": "officer.one@example.com", "password": PASSWORD},
    )
    assert login.status_code == 200
    # Staff: the password is only the first step; the new officer must enrol in 2FA.
    assert login.json()["mfa_required"] is True
    assert login.json()["mfa_stage"] == "enroll"
    assert "access_token" not in login.json()


async def test_create_user_conflicts_and_validation(
    client: AsyncClient, db_session: AsyncSession, admin: User
) -> None:
    headers = auth_headers(admin)
    await create_user(db_session, email="officer.one@example.com")
    dup = await client.post("/api/v1/users", headers=headers, json=_staff_body())
    assert dup.status_code == 409
    assert dup.json()["error"]["code"] == "EMAIL_TAKEN"

    agency, _ = await create_agency(db_session)
    _, foreign_team = await create_agency(db_session)
    assert foreign_team is not None
    cases: list[tuple[dict[str, Any], str]] = [
        ({"membership": {"agency_id": str(uuid.uuid4())}}, "body.membership.agency_id"),
        (
            {"membership": {"agency_id": str(agency.id), "team_id": str(foreign_team.id)}},
            "body.membership.team_id",
        ),
        ({"roles": []}, "body.roles"),
        ({"roles": ["overlord"]}, "body.roles.0"),
        ({"password": "1234567890"}, "body.password"),
    ]
    for overrides, field in cases:
        response = await client.post(
            "/api/v1/users", headers=headers, json=_staff_body(email="new@example.com", **overrides)
        )
        assert response.status_code == 422, overrides
        assert response.json()["error"]["details"][0]["field"] == field


# ----------------------------------------------------------------------------- update / roles


async def test_deactivate_user(client: AsyncClient, db_session: AsyncSession, admin: User) -> None:
    target = await create_user(db_session, email="victim@example.com", password=PASSWORD)
    tokens = (
        await client.post(
            "/api/v1/auth/login", json={"identifier": "victim@example.com", "password": PASSWORD}
        )
    ).json()

    response = await client.patch(
        f"/api/v1/users/{target.id}",
        headers=auth_headers(admin),
        json={"is_active": False, "full_name": "Renamed"},
    )
    assert response.status_code == 200
    assert response.json()["is_active"] is False
    assert response.json()["full_name"] == "Renamed"

    me = await client.get(
        "/api/v1/users/me", headers={"Authorization": f"Bearer {tokens['access_token']}"}
    )
    assert me.status_code == 403
    assert me.json()["error"]["code"] == "ACCOUNT_DISABLED"
    row = await db_session.scalar(
        select(RefreshToken)
        .where(RefreshToken.user_id == target.id)
        .execution_options(populate_existing=True)
    )
    assert row is not None and row.revoked_at is not None
    [entry] = await _audit(db_session, "user.status_changed")
    assert entry.details == {"is_active": False, "revoked_refresh_tokens": 1}

    reactivated = await client.patch(
        f"/api/v1/users/{target.id}", headers=auth_headers(admin), json={"is_active": True}
    )
    assert reactivated.json()["is_active"] is True


async def test_cannot_deactivate_self(
    client: AsyncClient, db_session: AsyncSession, admin: User
) -> None:
    response = await client.patch(
        f"/api/v1/users/{admin.id}", headers=auth_headers(admin), json={"is_active": False}
    )
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "CANNOT_DEACTIVATE_SELF"
    assert admin.is_active


async def test_replace_roles(client: AsyncClient, db_session: AsyncSession, admin: User) -> None:
    target = await create_user(db_session, roles=["citizen"])
    response = await client.put(
        f"/api/v1/users/{target.id}/roles",
        headers=auth_headers(admin),
        json={"roles": ["supervisor", "supervisor"]},
    )
    assert response.status_code == 200
    assert response.json()["roles"] == ["supervisor"]
    assert "reports:assign" in response.json()["permissions"]
    [entry] = await _audit(db_session, "user.roles_changed")
    assert entry.details == {"before": ["citizen"], "after": ["supervisor"]}

    # The new roles apply to the target's very next request.
    me = await client.get("/api/v1/users/me", headers=auth_headers(target))
    assert me.json()["roles"] == ["supervisor"]

    empty = await client.put(
        f"/api/v1/users/{target.id}/roles", headers=auth_headers(admin), json={"roles": []}
    )
    assert empty.status_code == 422


async def test_cannot_remove_own_admin_role(
    client: AsyncClient, db_session: AsyncSession, admin: User
) -> None:
    url = f"/api/v1/users/{admin.id}/roles"
    response = await client.put(url, headers=auth_headers(admin), json={"roles": ["supervisor"]})
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "CANNOT_REMOVE_OWN_ADMIN_ROLE"
    assert admin.role_codes == {"administrator"}

    keep = await client.put(
        url, headers=auth_headers(admin), json={"roles": ["administrator", "supervisor"]}
    )
    assert keep.status_code == 200
    assert keep.json()["roles"] == ["administrator", "supervisor"]


async def test_list_roles(client: AsyncClient, db_session: AsyncSession, admin: User) -> None:
    response = await client.get("/api/v1/roles", headers=auth_headers(admin))
    assert response.status_code == 200
    roles = {r["code"]: r for r in response.json()}
    assert set(roles) == {"administrator", "authority_officer", "citizen", "supervisor"}
    assert roles["citizen"]["permissions"] == ["reports:create", "reports:read_own"]
    assert "users:manage" in roles["administrator"]["permissions"]
