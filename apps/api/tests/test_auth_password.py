"""POST /auth/register and POST /auth/login."""

from __future__ import annotations

from typing import Any

import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from rh.modules.audit.models import AuditLog
from rh.modules.users.models import User
from rh.seed import seed_rbac
from tests.factories import create_user

PASSWORD = "correct horse battery"

SENSITIVE_KEYS = {"password", "password_hash", "code_hash", "token_hash"}


@pytest.fixture(autouse=True)
async def _rbac(db_session: AsyncSession) -> None:
    await seed_rbac(db_session)


def _register_body(**overrides: Any) -> dict[str, Any]:
    body: dict[str, Any] = {
        "email": "Ama.Mensah@Example.com",
        "password": PASSWORD,
        "full_name": "Ama Mensah",
    }
    body.update(overrides)
    return body


def _walk_keys(value: Any) -> set[str]:
    if isinstance(value, dict):
        return set(value) | {k for v in value.values() for k in _walk_keys(v)}
    if isinstance(value, list):
        return {k for v in value for k in _walk_keys(v)}
    return set()


async def _audit(session: AsyncSession, action: str) -> list[AuditLog]:
    return list((await session.scalars(select(AuditLog).where(AuditLog.action == action))).all())


# ----------------------------------------------------------------------------- register


async def test_register_creates_citizen_and_returns_tokens(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    response = await client.post(
        "/api/v1/auth/register", json=_register_body(phone="+233 24 123 4567")
    )
    assert response.status_code == 201, response.text
    data = response.json()
    assert data["token_type"] == "bearer"
    assert data["expires_in"] == 15 * 60
    assert data["refresh_expires_in"] == 7 * 24 * 3600
    user = data["user"]
    assert user["email"] == "ama.mensah@example.com"
    assert user["phone"] == "+233241234567"
    assert user["roles"] == ["citizen"]
    assert "reports:create" in user["permissions"]
    assert user["is_verified"] is False
    assert user["memberships"] == []
    assert user["last_login_at"] is not None
    assert not (_walk_keys(data) & SENSITIVE_KEYS)

    me = await client.get(
        "/api/v1/users/me", headers={"Authorization": f"Bearer {data['access_token']}"}
    )
    assert me.status_code == 200
    assert me.json()["id"] == user["id"]

    stored = await db_session.scalar(select(User).where(User.email == "ama.mensah@example.com"))
    assert stored is not None
    assert stored.password_hash and stored.password_hash != PASSWORD
    [entry] = await _audit(db_session, "auth.register")
    assert entry.entity_id == user["id"]
    assert entry.details == {"method": "password"}


async def test_register_rejects_role_from_client(client: AsyncClient) -> None:
    response = await client.post("/api/v1/auth/register", json=_register_body(roles=["admin"]))
    assert response.status_code == 422
    assert response.json()["error"]["details"][0]["field"] == "body.roles"


async def test_register_email_taken_is_case_insensitive(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    await create_user(db_session, email="ama.mensah@example.com")
    response = await client.post("/api/v1/auth/register", json=_register_body())
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "EMAIL_TAKEN"


async def test_register_phone_taken(client: AsyncClient, db_session: AsyncSession) -> None:
    await create_user(db_session, phone="+233241234567")
    response = await client.post(
        "/api/v1/auth/register", json=_register_body(phone="+233241234567")
    )
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "PHONE_TAKEN"


@pytest.mark.parametrize(
    ("overrides", "field"),
    [
        ({"password": "short1"}, "body.password"),
        ({"password": "1234567890123"}, "body.password"),
        ({"password": "x" * 129}, "body.password"),
        ({"email": "not-an-email"}, "body.email"),
        ({"phone": "0241234567"}, "body.phone"),
        ({"full_name": ""}, "body.full_name"),
    ],
)
async def test_register_validation(
    client: AsyncClient, overrides: dict[str, Any], field: str
) -> None:
    response = await client.post("/api/v1/auth/register", json=_register_body(**overrides))
    assert response.status_code == 422
    error = response.json()["error"]
    assert error["code"] == "VALIDATION_ERROR"
    assert error["details"][0]["field"] == field


# ----------------------------------------------------------------------------- login


async def _login(client: AsyncClient, identifier: str, password: str = PASSWORD) -> Any:
    return await client.post(
        "/api/v1/auth/login", json={"identifier": identifier, "password": password}
    )


async def test_login_with_email(client: AsyncClient, db_session: AsyncSession) -> None:
    user = await create_user(db_session, email="kofi@example.com", password=PASSWORD)
    assert user.last_login_at is None
    response = await _login(client, "  KOFI@example.com ")
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["user"]["id"] == str(user.id)
    assert data["user"]["last_login_at"] is not None
    assert data["access_token"] and data["refresh_token"]
    assert not (_walk_keys(data) & SENSITIVE_KEYS)
    [entry] = await _audit(db_session, "auth.login")
    assert entry.actor_user_id == user.id


async def test_login_with_phone(client: AsyncClient, db_session: AsyncSession) -> None:
    user = await create_user(db_session, phone="+233201112223", password=PASSWORD)
    response = await _login(client, "+233201112223")
    assert response.status_code == 200
    assert response.json()["user"]["id"] == str(user.id)


async def test_password_whitespace_is_significant(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    await create_user(db_session, email="space@example.com", password=" padded password ")
    assert (await _login(client, "space@example.com", " padded password ")).status_code == 200
    assert (await _login(client, "space@example.com", "padded password")).status_code == 401


async def test_wrong_password_and_unknown_user_look_the_same(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    await create_user(db_session, email="kofi@example.com", password=PASSWORD)
    wrong = await _login(client, "kofi@example.com", "wrong password!")
    unknown = await _login(client, "nobody@example.com")
    bad_phone = await _login(client, "+12")
    for response in (wrong, unknown, bad_phone):
        assert response.status_code == 401
        assert response.json()["error"]["code"] == "INVALID_CREDENTIALS"
    assert wrong.json()["error"]["message"] == unknown.json()["error"]["message"]

    failures = await _audit(db_session, "auth.login_failed")
    # Identifiers are masked (RW-SEC-09): first letter + domain, or a masked phone.
    assert {f.details["identifier"] for f in failures} == {
        "k***@example.com",
        "n***@example.com",
        "***",
    }
    for failure in failures:
        assert "password" not in failure.details
        assert PASSWORD not in str(failure.details)


async def test_otp_only_account_cannot_password_login(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    await create_user(db_session, phone="+233201112224")  # no password
    response = await _login(client, "+233201112224")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "INVALID_CREDENTIALS"


async def test_disabled_account(client: AsyncClient, db_session: AsyncSession) -> None:
    await create_user(db_session, email="off@example.com", password=PASSWORD, is_active=False)
    response = await _login(client, "off@example.com")
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "ACCOUNT_DISABLED"
    # Without the right password a disabled account is indistinguishable from others.
    wrong = await _login(client, "off@example.com", "wrong password!")
    assert wrong.status_code == 401
    assert wrong.json()["error"]["code"] == "INVALID_CREDENTIALS"


async def test_login_validation(client: AsyncClient) -> None:
    response = await client.post("/api/v1/auth/login", json={"identifier": "a@b.co"})
    assert response.status_code == 422
