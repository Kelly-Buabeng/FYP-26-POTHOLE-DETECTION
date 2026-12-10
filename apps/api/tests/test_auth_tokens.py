"""POST /auth/refresh (rotation, reuse detection) and POST /auth/logout."""

from __future__ import annotations

import uuid
from datetime import timedelta
from typing import Any

import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from rh.core.security import create_access_token, create_refresh_token, decode_token
from rh.modules.audit.models import AuditLog
from rh.modules.auth.models import RefreshToken
from rh.modules.users.models import User
from tests.factories import create_user

PASSWORD = "correct horse battery"


@pytest.fixture
async def user(db_session: AsyncSession) -> User:
    return await create_user(db_session, email="token@example.com", password=PASSWORD)


async def _login(client: AsyncClient) -> dict[str, Any]:
    response = await client.post(
        "/api/v1/auth/login", json={"identifier": "token@example.com", "password": PASSWORD}
    )
    assert response.status_code == 200, response.text
    return response.json()


async def _refresh(client: AsyncClient, token: str) -> Any:
    return await client.post("/api/v1/auth/refresh", json={"refresh_token": token})


def _jti(token: str) -> uuid.UUID:
    return uuid.UUID(decode_token(token, "refresh")["jti"])


async def _row(session: AsyncSession, token: str) -> RefreshToken:
    row = await session.scalar(
        select(RefreshToken)
        .where(RefreshToken.id == _jti(token))
        .execution_options(populate_existing=True)
    )
    assert row is not None
    return row


async def test_login_stores_refresh_token_row(
    client: AsyncClient, db_session: AsyncSession, user: User
) -> None:
    tokens = await _login(client)
    row = await _row(db_session, tokens["refresh_token"])
    assert row.user_id == user.id
    assert row.revoked_at is None
    assert row.user_agent  # httpx sends one


async def test_refresh_rotates(client: AsyncClient, db_session: AsyncSession, user: User) -> None:
    first = await _login(client)
    response = await _refresh(client, first["refresh_token"])
    assert response.status_code == 200, response.text
    second = response.json()
    assert second["refresh_token"] != first["refresh_token"]
    assert second["user"]["id"] == str(user.id)

    old = await _row(db_session, first["refresh_token"])
    assert old.revoked_at is not None
    assert old.replaced_by_id == _jti(second["refresh_token"])

    me = await client.get(
        "/api/v1/users/me", headers={"Authorization": f"Bearer {second['access_token']}"}
    )
    assert me.status_code == 200

    third = await _refresh(client, second["refresh_token"])
    assert third.status_code == 200


async def test_reuse_revokes_every_session(
    client: AsyncClient, db_session: AsyncSession, user: User
) -> None:
    other_device = await _login(client)
    first = await _login(client)
    second = (await _refresh(client, first["refresh_token"])).json()

    reused = await _refresh(client, first["refresh_token"])
    assert reused.status_code == 401
    assert reused.json()["error"]["code"] == "TOKEN_REUSED"

    # The legitimate successor and the other device are signed out too.
    for token in (second["refresh_token"], other_device["refresh_token"]):
        assert (await _row(db_session, token)).revoked_at is not None
        assert (await _refresh(client, token)).json()["error"]["code"] == "TOKEN_REUSED"

    entries = (
        await db_session.scalars(
            select(AuditLog).where(AuditLog.action == "auth.token_reuse_detected")
        )
    ).all()
    assert entries
    assert entries[0].entity_id == str(user.id)


@pytest.mark.parametrize("kind", ["garbage", "access", "unknown_jti"])
async def test_refresh_invalid_token(client: AsyncClient, user: User, kind: str) -> None:
    token = {
        "garbage": "not-a-jwt",
        "access": create_access_token(user.id),
        "unknown_jti": create_refresh_token(user.id),  # signed, but never issued
    }[kind]
    response = await _refresh(client, token)
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "INVALID_TOKEN"


async def test_refresh_expired_token(client: AsyncClient, user: User) -> None:
    token = create_refresh_token(user.id, expires_delta=timedelta(seconds=-5))
    response = await _refresh(client, token)
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "TOKEN_EXPIRED"


async def test_refresh_disabled_user(
    client: AsyncClient, db_session: AsyncSession, user: User
) -> None:
    tokens = await _login(client)
    user.is_active = False
    await db_session.flush()
    response = await _refresh(client, tokens["refresh_token"])
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "ACCOUNT_DISABLED"


async def test_logout_revokes_and_is_idempotent(
    client: AsyncClient, db_session: AsyncSession, user: User
) -> None:
    tokens = await _login(client)
    body = {"refresh_token": tokens["refresh_token"]}
    first = await client.post("/api/v1/auth/logout", json=body)
    assert first.status_code == 204
    assert first.content == b""
    assert (await _row(db_session, tokens["refresh_token"])).revoked_at is not None
    assert (await client.post("/api/v1/auth/logout", json=body)).status_code == 204

    after = await _refresh(client, tokens["refresh_token"])
    assert after.status_code == 401


async def test_logout_expired_token_is_noop(client: AsyncClient, user: User) -> None:
    token = create_refresh_token(user.id, expires_delta=timedelta(seconds=-5))
    response = await client.post("/api/v1/auth/logout", json={"refresh_token": token})
    assert response.status_code == 204


async def test_logout_forged_token(client: AsyncClient) -> None:
    response = await client.post("/api/v1/auth/logout", json={"refresh_token": "forged"})
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "INVALID_TOKEN"
