"""GET/PATCH /users/me and POST /users/me/password."""

from __future__ import annotations

from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from rh.modules.agencies.models import AgencyMembership, MembershipPosition
from rh.modules.audit.models import AuditLog
from rh.modules.auth.models import RefreshToken
from tests.factories import auth_headers, create_agency, create_user

PASSWORD = "correct horse battery"
NEW_PASSWORD = "another long passphrase"


async def test_me_requires_token(client: AsyncClient) -> None:
    response = await client.get("/api/v1/users/me")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "NOT_AUTHENTICATED"


async def test_me_disabled_account(client: AsyncClient, db_session: AsyncSession) -> None:
    user = await create_user(db_session, is_active=False)
    response = await client.get("/api/v1/users/me", headers=auth_headers(user))
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "ACCOUNT_DISABLED"


async def test_me_shape(client: AsyncClient, db_session: AsyncSession) -> None:
    user = await create_user(
        db_session, roles=["authority_officer"], phone="+233241000001", password=PASSWORD
    )
    agency, team = await create_agency(db_session)
    assert team is not None
    db_session.add(
        AgencyMembership(
            user_id=user.id,
            agency_id=agency.id,
            team_id=team.id,
            position=MembershipPosition.SUPERVISOR,
        )
    )
    await db_session.flush()

    response = await client.get("/api/v1/users/me", headers=auth_headers(user))
    assert response.status_code == 200
    data = response.json()
    assert set(data) == {
        "id",
        "email",
        "phone",
        "full_name",
        "is_active",
        "is_verified",
        "roles",
        "permissions",
        "memberships",
        "mfa_required",
        "mfa_enabled",
        "created_at",
        "last_login_at",
    }
    assert data["roles"] == ["authority_officer"]
    assert data["mfa_required"] is True
    assert data["mfa_enabled"] is False
    assert data["permissions"] == sorted(data["permissions"])
    assert "reports:update_status" in data["permissions"]
    assert data["memberships"] == [
        {
            "agency_id": str(agency.id),
            "agency_name": "Test Agency",
            "agency_code": agency.code,
            "team_id": str(team.id),
            "team_name": "Roads",
            "position": "supervisor",
            "is_active": True,
        }
    ]


async def test_update_me(client: AsyncClient, db_session: AsyncSession) -> None:
    user = await create_user(db_session)
    response = await client.patch(
        "/api/v1/users/me", headers=auth_headers(user), json={"full_name": "  Efua Owusu "}
    )
    assert response.status_code == 200
    assert response.json()["full_name"] == "Efua Owusu"
    assert user.full_name == "Efua Owusu"


async def test_update_me_rejects_email_and_roles(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    user = await create_user(db_session)
    for body in (
        {"full_name": "X", "email": "new@example.com"},
        {"full_name": "X", "roles": ["administrator"]},
        {},
    ):
        response = await client.patch("/api/v1/users/me", headers=auth_headers(user), json=body)
        assert response.status_code == 422


async def _login(client: AsyncClient, email: str, password: str):
    return await client.post("/api/v1/auth/login", json={"identifier": email, "password": password})


async def test_change_password(client: AsyncClient, db_session: AsyncSession) -> None:
    user = await create_user(db_session, email="pw@example.com", password=PASSWORD)
    tokens = (await _login(client, "pw@example.com", PASSWORD)).json()

    response = await client.post(
        "/api/v1/users/me/password",
        headers=auth_headers(user),
        json={"current_password": PASSWORD, "new_password": NEW_PASSWORD},
    )
    assert response.status_code == 204

    # Every refresh token is revoked; old password no longer works, the new one does.
    active = (
        await db_session.scalars(
            select(RefreshToken)
            .where(RefreshToken.user_id == user.id, RefreshToken.revoked_at.is_(None))
            .execution_options(populate_existing=True)
        )
    ).all()
    assert active == []
    refresh = await client.post(
        "/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]}
    )
    assert refresh.status_code == 401
    assert (await _login(client, "pw@example.com", PASSWORD)).status_code == 401
    assert (await _login(client, "pw@example.com", NEW_PASSWORD)).status_code == 200

    entry = await db_session.scalar(
        select(AuditLog).where(AuditLog.action == "user.password_changed")
    )
    assert entry is not None and entry.details == {"revoked_refresh_tokens": 1}


async def test_change_password_errors(client: AsyncClient, db_session: AsyncSession) -> None:
    user = await create_user(db_session, password=PASSWORD)
    otp_only = await create_user(db_session, phone="+233241000002")
    cases = [
        (user, {"current_password": "wrong password", "new_password": NEW_PASSWORD}, 422,
         "INVALID_CURRENT_PASSWORD"),
        (user, {"current_password": PASSWORD, "new_password": PASSWORD}, 422,
         "PASSWORD_UNCHANGED"),
        (user, {"current_password": PASSWORD, "new_password": "short"}, 422, "VALIDATION_ERROR"),
        (otp_only, {"current_password": "anything at all", "new_password": NEW_PASSWORD}, 422,
         "INVALID_CURRENT_PASSWORD"),
    ]  # fmt: skip
    for who, body, status, code in cases:
        response = await client.post(
            "/api/v1/users/me/password", headers=auth_headers(who), json=body
        )
        assert response.status_code == status, body
        assert response.json()["error"]["code"] == code


async def test_change_password_requires_token(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/users/me/password",
        json={"current_password": PASSWORD, "new_password": NEW_PASSWORD},
    )
    assert response.status_code == 401
