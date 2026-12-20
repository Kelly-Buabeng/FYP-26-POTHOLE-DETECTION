"""Backend vs web audit, work package 1: small additive changes.

F-08 optional full name, F-16 observation fields, F-31 severity / priority reason,
F-18 ``Idempotency-Key`` alias + CORS, F-24 ``X-Correlation-ID``, F-35 ``Retry-After``
on the Redis-down 503. Requests mirror what the web form sends.
"""

from __future__ import annotations

import socket
import uuid
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from rh.core.config import Settings, get_settings
from rh.core.ratelimit import LIMITER_UNAVAILABLE_RETRY_AFTER_SECONDS
from rh.modules.reports.models import Report
from rh.modules.users.models import User
from rh.seed import seed_categories, seed_rbac
from tests.factories import auth_headers, create_user, use_local_storage

#: Test-only sign-up secret (named constant so scanners don't flag a literal).
SIGNUP_SECRET = "Kwame-Nkrumah-Circle-9"
WEB_ORIGIN = "http://localhost:3000"
REPORTS = "/api/v1/reports"
ACCRA = {"latitude": 5.558, "longitude": -0.184, "accuracy_m": 30}


@pytest.fixture(autouse=True)
async def _seed(app: FastAPI, db_session: AsyncSession, tmp_path: Path) -> None:
    await seed_rbac(db_session)
    await seed_categories(db_session)
    use_local_storage(app, tmp_path)


def report_body(**overrides: Any) -> dict[str, Any]:
    body: dict[str, Any] = {
        "category": "pothole",
        "description": "Pothole on Castle Road.",
        "location": dict(ACCRA),
    }
    body.update(overrides)
    return body


# ----------------------------------------------------------------------------- F-08


async def test_register_with_email_and_password_only(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    """Exactly what the web sign-up form collects."""
    response = await client.post(
        "/api/v1/auth/register", json={"email": "ama@example.test", "password": SIGNUP_SECRET}
    )
    assert response.status_code == 201, response.text
    assert response.json()["user"]["full_name"] is None
    user = await db_session.scalar(select(User).where(User.email == "ama@example.test"))
    assert user is not None and user.role_codes == {"citizen"}


async def test_register_still_accepts_full_name_and_checks_password(client: AsyncClient) -> None:
    ok = await client.post(
        "/api/v1/auth/register",
        json={"email": "kofi@example.com", "password": SIGNUP_SECRET, "full_name": "Kofi"},
    )
    assert ok.status_code == 201
    assert ok.json()["user"]["full_name"] == "Kofi"
    short = await client.post(
        "/api/v1/auth/register", json={"email": "esi@example.com", "password": "preview-a"}
    )
    assert short.status_code == 422  # 10-character minimum is unchanged (D-07)
    empty = await client.post(
        "/api/v1/auth/register",
        json={"email": "esi@example.com", "password": SIGNUP_SECRET, "full_name": ""},
    )
    assert empty.status_code == 422


async def test_register_cannot_choose_a_role(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/auth/register",
        json={"email": "x@example.com", "password": SIGNUP_SECRET, "roles": ["administrator"]},
    )
    assert response.status_code == 422


# ----------------------------------------------------------------------------- F-16 / F-31


async def test_observation_fields_are_stored_and_returned(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    citizen = await create_user(db_session)
    body = report_body(
        road="Castle Road",
        landmark="Osu Castle gate",
        reported_region="Greater Accra",
        reported_district="Korle Klottey",
        recurrence="Recurring",
        traffic_impact="Slower traffic",
        obstruction="Outer lane",
        location_source="device",
        match_decision="different",
    )
    response = await client.post(REPORTS, json=body, headers=auth_headers(citizen))
    assert response.status_code == 201, response.text
    out = response.json()
    for key in (
        "road",
        "landmark",
        "reported_region",
        "reported_district",
        "recurrence",
        "traffic_impact",
        "obstruction",
        "location_source",
        "match_decision",
    ):
        assert out[key] == body[key]
    assert out["severity"] is None and out["priority_reason"] is None
    assert out["region"] is None  # derived field is unchanged


@pytest.mark.parametrize("source", ["gps", "manual", "derived", "device", "adjusted"])
async def test_location_source_accepts_both_web_vocabularies(
    client: AsyncClient, db_session: AsyncSession, source: str
) -> None:
    citizen = await create_user(db_session)
    response = await client.post(
        REPORTS, json=report_body(location_source=source), headers=auth_headers(citizen)
    )
    assert response.status_code == 201
    assert response.json()["location_source"] == source


@pytest.mark.parametrize(
    "field,value",
    [
        ("location_source", "satellite"),
        ("recurrence", "Daily"),
        ("traffic_impact", "Gridlock"),
        ("match_decision", "maybe"),
        ("road", "x" * 201),
        ("severity", "high"),  # staff-only, never from the reporter
        ("priority_reason", "urgent"),
    ],
)
async def test_bad_observation_values_rejected(
    client: AsyncClient, db_session: AsyncSession, field: str, value: str
) -> None:
    citizen = await create_user(db_session)
    response = await client.post(
        REPORTS, json=report_body(**{field: value}), headers=auth_headers(citizen)
    )
    assert response.status_code == 422


async def test_existing_route_description_limit_unchanged(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    """The 2000-character limit (F-17) applies to the web route only."""
    citizen = await create_user(db_session)
    response = await client.post(
        REPORTS, json=report_body(description="x" * 1001), headers=auth_headers(citizen)
    )
    assert response.status_code == 422


# ----------------------------------------------------------------------------- F-18


async def test_idempotency_key_header_alias(client: AsyncClient, db_session: AsyncSession) -> None:
    citizen = await create_user(db_session)
    key = str(uuid.uuid4())
    headers = {**auth_headers(citizen), "Idempotency-Key": key}
    first = await client.post(REPORTS, json=report_body(), headers=headers)
    again = await client.post(REPORTS, json=report_body(), headers=headers)
    body_key = await client.post(
        REPORTS, json=report_body(client_request_id=key), headers=auth_headers(citizen)
    )
    assert first.status_code == 201
    assert again.status_code == 200 and again.json()["id"] == first.json()["id"]
    assert body_key.status_code == 200 and body_key.json()["id"] == first.json()["id"]
    count = len((await db_session.scalars(select(Report))).all())
    assert count == 1


async def test_mobile_route_keeps_returning_original_on_changed_body(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    """Decision 5: only the web routes answer 409; mobile behaviour is unchanged."""
    citizen = await create_user(db_session)
    headers = {**auth_headers(citizen), "Idempotency-Key": "retry-1"}
    first = await client.post(REPORTS, json=report_body(), headers=headers)
    changed = await client.post(REPORTS, json=report_body(description="other"), headers=headers)
    assert changed.status_code == 200
    assert changed.json()["id"] == first.json()["id"]


async def test_header_and_body_keys_must_agree(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    citizen = await create_user(db_session)
    response = await client.post(
        REPORTS,
        json=report_body(client_request_id="a"),
        headers={**auth_headers(citizen), "Idempotency-Key": "b"},
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "IDEMPOTENCY_KEY_MISMATCH"
    too_long = await client.post(
        REPORTS, json=report_body(), headers={**auth_headers(citizen), "Idempotency-Key": "k" * 65}
    )
    assert too_long.status_code == 422


async def test_idempotency_key_is_per_user(client: AsyncClient, db_session: AsyncSession) -> None:
    ama, kofi = await create_user(db_session), await create_user(db_session)
    a = await client.post(
        REPORTS, json=report_body(), headers={**auth_headers(ama), "Idempotency-Key": "same"}
    )
    k = await client.post(
        REPORTS, json=report_body(), headers={**auth_headers(kofi), "Idempotency-Key": "same"}
    )
    assert a.status_code == k.status_code == 201
    assert a.json()["id"] != k.json()["id"]


async def test_cors_preflight_allows_idempotency_key(app: FastAPI, settings: Settings) -> None:
    origin = settings.cors_origins[0]
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        response = await c.options(
            REPORTS,
            headers={
                "Origin": origin,
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "authorization,content-type,idempotency-key",
            },
        )
    assert response.status_code == 200
    assert "idempotency-key" in response.headers["access-control-allow-headers"].lower()


# ----------------------------------------------------------------------------- F-24


async def test_correlation_id_mirrors_request_id(client: AsyncClient, settings: Settings) -> None:
    response = await client.get(
        "/api/v1/health",
        headers={"X-Request-ID": "web-abc-123", "Origin": settings.cors_origins[0]},
    )
    assert response.headers["x-request-id"] == "web-abc-123"
    assert response.headers["x-correlation-id"] == "web-abc-123"
    assert "x-correlation-id" in response.headers["access-control-expose-headers"].lower()
    generated = await client.get("/api/v1/health")
    assert generated.headers["x-correlation-id"] == generated.headers["x-request-id"]


async def test_correlation_id_on_errors(client: AsyncClient) -> None:
    response = await client.get("/api/v1/users/me")
    assert response.status_code == 401
    assert response.headers["x-correlation-id"] == response.json()["error"]["request_id"]


# ----------------------------------------------------------------------------- F-35


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


async def _client_for(settings: Settings, db_session: AsyncSession) -> AsyncIterator[AsyncClient]:
    from rh.core.db import get_session
    from rh.main import create_app

    application = create_app(settings)

    async def _session() -> AsyncIterator[AsyncSession]:
        yield db_session

    application.dependency_overrides[get_session] = _session
    application.dependency_overrides[get_settings] = lambda: settings
    async with AsyncClient(transport=ASGITransport(app=application), base_url="http://t") as c:
        yield c
    await application.state.rate_limiter.close()


async def test_redis_down_503_has_retry_after(db_session: AsyncSession) -> None:
    settings = get_settings().model_copy(
        update={
            "rate_limit_backend": "redis",
            "redis_url": f"redis://127.0.0.1:{_free_port()}/0",
            "redis_timeout_seconds": 0.2,
        }
    )
    async for client in _client_for(settings, db_session):
        response = await client.post(
            "/api/v1/auth/login", json={"identifier": "x@example.com", "password": SIGNUP_SECRET}
        )
        assert response.status_code == 503
        assert response.json()["error"]["code"] == "RATE_LIMITER_UNAVAILABLE"
        assert response.headers["retry-after"] == str(LIMITER_UNAVAILABLE_RETRY_AFTER_SECONDS)
