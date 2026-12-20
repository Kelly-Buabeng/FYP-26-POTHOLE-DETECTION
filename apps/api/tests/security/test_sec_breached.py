"""D-07: common and breached passwords are refused (local list + HIBP k-anonymity)."""

from __future__ import annotations

import hashlib
import urllib.request
from typing import Any

import pytest
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from rh.core.config import Settings, get_settings
from rh.core.errors import ValidationAppError
from rh.modules.auth import breached
from rh.seed import seed_rbac
from tests.factories import auth_headers, create_user

PASSWORD = "correct horse battery"
# Check modes as constants: scanners read `password_...: "<value>"` as a secret.
MODE_HIBP, MODE_LOCAL, MODE_OFF = "hibp", "local", "off"
STRONG = "violet tractor seventeen"


@pytest.fixture(autouse=True)
async def _rbac(db_session: AsyncSession) -> None:
    await seed_rbac(db_session)


def _sha1(text: str) -> str:
    """The Pwned Passwords API is keyed by SHA-1; this mirrors it, it stores nothing."""
    return hashlib.sha1(text.encode(), usedforsecurity=False).hexdigest().upper()


def _range_body(password: str, count: int) -> str:
    """A Pwned Passwords range response containing ``password`` with ``count``."""
    suffix = _sha1(password)[5:]
    low = "0" * 34 + "A:3"
    high = "F" * 35 + ":0"
    return f"{low}\r\n{suffix}:{count}\r\n{high}"


def _with_settings(app: FastAPI, **overrides: object) -> Settings:
    settings = get_settings().model_copy(update=overrides)
    app.dependency_overrides[get_settings] = lambda: settings
    return settings


# ----------------------------------------------------------------------------- unit


def test_common_passwords() -> None:
    for bad in ("password123", "Password123", "QWERTYUIOP", "road watch 2026", "accra12345"):
        assert breached.is_common(bad), bad
    assert not breached.is_common(STRONG)


def test_mode_defaults_by_environment() -> None:
    assert breached.effective_mode(Settings(environment="development")) == "local"
    assert breached.effective_mode(Settings(environment="test")) == "local"
    prod = Settings(environment="production", jwt_secret_key="x" * 40, data_encryption_key="d" * 40)
    assert breached.effective_mode(prod) == "hibp"
    assert breached.effective_mode(Settings(password_breach_check=MODE_OFF)) == "off"


async def test_only_a_five_character_hash_prefix_leaves_the_server(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen: list[urllib.request.Request] = []

    class _Response:
        def __enter__(self) -> _Response:
            return self

        def __exit__(self, *exc: object) -> None:
            return None

        def read(self) -> bytes:
            return _range_body(STRONG, 0).encode()

    def fake_urlopen(request: urllib.request.Request, timeout: float) -> _Response:
        seen.append(request)
        assert timeout <= 5
        return _Response()

    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
    assert await breached.breach_count(STRONG) == 0
    [request] = seen
    digest = _sha1(STRONG)
    assert request.full_url == f"https://api.pwnedpasswords.com/range/{digest[:5]}"
    assert request.get_header("Add-padding") == "true"
    sent = request.full_url + str(request.header_items())
    assert STRONG not in sent and digest[5:] not in sent


async def test_breach_count_parsing(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(breached, "_fetch_range", lambda prefix: _range_body(STRONG, 42))
    assert await breached.breach_count(STRONG) == 42
    monkeypatch.setattr(breached, "_fetch_range", lambda prefix: _range_body(STRONG, 0))
    assert await breached.breach_count(STRONG) == 0  # padding entry
    monkeypatch.setattr(breached, "_fetch_range", lambda prefix: _range_body("other pw x", 9))
    assert await breached.breach_count(STRONG) == 0


async def test_hibp_outage_fails_open(monkeypatch: pytest.MonkeyPatch) -> None:
    def down(prefix: str) -> str:
        raise TimeoutError

    monkeypatch.setattr(breached, "_fetch_range", down)
    assert await breached.breach_count(STRONG) is None
    settings = get_settings().model_copy(update={"password_breach_check": MODE_HIBP})
    await breached.ensure_not_breached(STRONG, field="body.password", settings=settings)
    # The local list still applies during an outage.
    with pytest.raises(ValidationAppError):
        await breached.ensure_not_breached("password123", field="f", settings=settings)


async def test_modes(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[str] = []

    def fetch(prefix: str) -> str:
        calls.append(prefix)
        return _range_body(STRONG, 5)

    monkeypatch.setattr(breached, "_fetch_range", fetch)
    base = get_settings()
    hibp = base.model_copy(update={"password_breach_check": MODE_HIBP})
    with pytest.raises(ValidationAppError) as exc_info:
        await breached.ensure_not_breached(STRONG, field="body.password", settings=hibp)
    assert exc_info.value.code == "PASSWORD_BREACHED"
    # local and off never call the API.
    local = base.model_copy(update={"password_breach_check": MODE_LOCAL})
    await breached.ensure_not_breached(STRONG, field="f", settings=local)
    off = base.model_copy(update={"password_breach_check": MODE_OFF})
    await breached.ensure_not_breached("password123", field="f", settings=off)
    assert len(calls) == 1


# ----------------------------------------------------------------------------- endpoints


def _assert_breached(response: Any, field: str) -> None:
    assert response.status_code == 422, response.text
    error = response.json()["error"]
    assert error["code"] == "PASSWORD_BREACHED"
    assert error["details"][0]["field"] == field


async def test_register_refuses_common_password(client: AsyncClient) -> None:
    body = {"email": "ama@example.com", "full_name": "Ama", "password": "password123"}
    _assert_breached(await client.post("/api/v1/auth/register", json=body), "body.password")
    ok = await client.post("/api/v1/auth/register", json={**body, "password": STRONG})
    assert ok.status_code == 201


async def test_register_refuses_hibp_breached_password(
    app: FastAPI, client: AsyncClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    get_settings.cache_clear()
    monkeypatch.setenv("PASSWORD_BREACH_CHECK", MODE_HIBP)
    try:
        monkeypatch.setattr(breached, "_fetch_range", lambda prefix: _range_body(STRONG, 3))
        body = {"email": "kofi@example.com", "full_name": "Kofi", "password": STRONG}
        _assert_breached(await client.post("/api/v1/auth/register", json=body), "body.password")
    finally:
        get_settings.cache_clear()


async def test_password_change_refuses_common_password(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    user = await create_user(db_session, email="esi@example.com", password=PASSWORD)
    response = await client.post(
        "/api/v1/users/me/password",
        headers=auth_headers(user),
        json={"current_password": PASSWORD, "new_password": "qwertyuiop"},
    )
    _assert_breached(response, "body.new_password")
    # Nothing changed: the old password still signs in.
    login = await client.post(
        "/api/v1/auth/login", json={"identifier": "esi@example.com", "password": PASSWORD}
    )
    assert login.status_code == 200


async def test_admin_cannot_give_staff_a_common_password(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    admin = await create_user(db_session, roles=["administrator"])
    response = await client.post(
        "/api/v1/users",
        headers=auth_headers(admin),
        json={
            "email": "officer@example.com",
            "full_name": "Officer",
            "password": "roadwatch2026",
            "roles": ["authority_officer"],
        },
    )
    _assert_breached(response, "body.password")
