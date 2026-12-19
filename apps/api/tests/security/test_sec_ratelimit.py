"""RW-SEC-01: brute-force / abuse rate limits on auth, report and upload endpoints."""

from __future__ import annotations

import pytest
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from rh.core.config import Settings, get_settings
from rh.core.ratelimit import InMemoryRateLimiter, Rate
from rh.modules.auth.sms import get_sms_sender
from rh.seed import seed_categories, seed_rbac
from tests.factories import FakeSmsSender, auth_headers, create_user

PASSWORD = "correct horse battery"
LOGIN = "/api/v1/auth/login"


@pytest.fixture(autouse=True)
async def _rbac(db_session: AsyncSession) -> None:
    await seed_rbac(db_session)


def _with_settings(app: FastAPI, **overrides: object) -> Settings:
    settings = get_settings().model_copy(update=overrides)
    app.dependency_overrides[get_settings] = lambda: settings
    return settings


# ----------------------------------------------------------------------------- limiter unit


async def test_in_memory_limiter_sliding_window() -> None:
    now = [1000.0]
    limiter = InMemoryRateLimiter(clock=lambda: now[0])
    rate = Rate(limit=2, window_seconds=60)
    assert await limiter.hit("k", rate) is None
    assert await limiter.hit("k", rate) is None
    retry = await limiter.hit("k", rate)
    assert retry is not None and 0 < retry <= 60
    assert await limiter.hit("other", rate) is None  # keys are independent
    now[0] += 61
    assert await limiter.hit("k", rate) is None  # window slid


async def test_in_memory_limiter_peek_does_not_consume() -> None:
    limiter = InMemoryRateLimiter()
    rate = Rate(limit=1, window_seconds=60)
    assert await limiter.peek("k", rate) is None
    assert await limiter.peek("k", rate) is None
    assert await limiter.hit("k", rate) is None
    assert await limiter.peek("k", rate) is not None


async def test_in_memory_limiter_bounds_memory() -> None:
    limiter = InMemoryRateLimiter(max_keys=10)
    rate = Rate(limit=5, window_seconds=60)
    for i in range(50):
        await limiter.hit(f"k{i}", rate)
    assert len(limiter) <= 10


def test_rate_parse() -> None:
    assert Rate.parse("10/60") == Rate(limit=10, window_seconds=60)
    with pytest.raises(ValueError):
        Rate.parse("ten per minute")
    with pytest.raises(ValueError):
        Settings(rate_limit_login_ip="0/60")


# ----------------------------------------------------------------------------- endpoints


async def test_login_is_rate_limited_per_ip(client: AsyncClient, app: FastAPI) -> None:
    _with_settings(app, rate_limit_login_ip="3/300", rate_limit_login_account="100/900")
    for i in range(3):
        response = await client.post(
            LOGIN, json={"identifier": f"nobody{i}@example.com", "password": "wrong password!"}
        )
        assert response.status_code == 401
    response = await client.post(
        LOGIN, json={"identifier": "nobody9@example.com", "password": "wrong password!"}
    )
    assert response.status_code == 429, response.text
    assert response.json()["error"]["code"] == "RATE_LIMITED"
    assert int(response.headers["Retry-After"]) >= 1


async def test_login_failures_are_limited_per_account(
    client: AsyncClient, app: FastAPI, db_session: AsyncSession
) -> None:
    """Default settings: 10 failed passwords for one account lock it for the window,
    even for the correct password (credential stuffing / online guessing)."""
    await create_user(db_session, email="victim@example.com", password=PASSWORD)
    _with_settings(app, rate_limit_login_ip="1000/300")
    for _ in range(10):
        response = await client.post(
            LOGIN, json={"identifier": "Victim@Example.com", "password": "guess guess guess"}
        )
        assert response.status_code == 401
    response = await client.post(
        LOGIN, json={"identifier": "victim@example.com", "password": PASSWORD}
    )
    assert response.status_code == 429, response.text


async def test_successful_logins_do_not_count_against_account(
    client: AsyncClient, app: FastAPI, db_session: AsyncSession
) -> None:
    await create_user(db_session, email="ok@example.com", password=PASSWORD)
    _with_settings(app, rate_limit_login_ip="1000/300", rate_limit_login_account="2/900")
    for _ in range(4):
        response = await client.post(
            LOGIN, json={"identifier": "ok@example.com", "password": PASSWORD}
        )
        assert response.status_code == 200, response.text


async def test_register_is_rate_limited_per_ip(client: AsyncClient, app: FastAPI) -> None:
    _with_settings(app, rate_limit_register_ip="2/3600")
    statuses = []
    for i in range(3):
        response = await client.post(
            "/api/v1/auth/register",
            json={"email": f"r{i}@example.com", "password": PASSWORD, "full_name": "R"},
        )
        statuses.append(response.status_code)
    assert statuses == [201, 201, 429]


async def test_otp_request_is_rate_limited_per_ip(client: AsyncClient, app: FastAPI) -> None:
    """SMS pumping: one client cycling through many phone numbers."""
    sms = FakeSmsSender()
    app.dependency_overrides[get_sms_sender] = lambda: sms
    statuses = []
    for i in range(11):  # default 10/hour per IP
        response = await client.post(
            "/api/v1/auth/otp/request", json={"phone": f"+2332410000{i:02d}"}
        )
        statuses.append(response.status_code)
    assert statuses[:10] == [202] * 10
    assert statuses[10] == 429
    assert len(sms.messages) == 10


async def test_otp_verify_is_rate_limited_per_ip(client: AsyncClient, app: FastAPI) -> None:
    _with_settings(app, rate_limit_otp_verify_ip="2/900")
    statuses = []
    for i in range(3):
        response = await client.post(
            "/api/v1/auth/otp/verify", json={"phone": f"+2332420000{i:02d}", "code": "123456"}
        )
        statuses.append(response.status_code)
    assert statuses == [400, 400, 429]


async def test_refresh_is_rate_limited_per_ip(client: AsyncClient, app: FastAPI) -> None:
    _with_settings(app, rate_limit_refresh_ip="2/300")
    statuses = []
    for _ in range(3):
        response = await client.post("/api/v1/auth/refresh", json={"refresh_token": "x.y.z"})
        statuses.append(response.status_code)
    assert statuses == [401, 401, 429]


async def test_report_creation_is_rate_limited_per_user(
    client: AsyncClient, app: FastAPI, db_session: AsyncSession
) -> None:
    await seed_categories(db_session)
    _with_settings(app, rate_limit_reports_user="2/3600")
    citizen = await create_user(db_session)
    other = await create_user(db_session)
    body = {"category": "pothole", "location": {"latitude": 5.65, "longitude": -0.19}}
    statuses = [
        (await client.post("/api/v1/reports", json=body, headers=auth_headers(citizen))).status_code
        for _ in range(3)
    ]
    assert statuses == [201, 201, 429]
    # Another user is not affected.
    response = await client.post("/api/v1/reports", json=body, headers=auth_headers(other))
    assert response.status_code == 201


async def test_upload_registration_is_rate_limited_per_user(
    client: AsyncClient, app: FastAPI, db_session: AsyncSession
) -> None:
    _with_settings(app, rate_limit_uploads_user="1/3600")
    citizen = await create_user(db_session)
    body = {"filename": "a.jpg", "content_type": "image/jpeg", "size_bytes": 100}
    first = await client.post("/api/v1/uploads", json=body, headers=auth_headers(citizen))
    second = await client.post("/api/v1/uploads", json=body, headers=auth_headers(citizen))
    assert (first.status_code, second.status_code) == (201, 429)


async def test_rate_limiting_can_be_disabled(client: AsyncClient, app: FastAPI) -> None:
    _with_settings(app, rate_limit_enabled=False, rate_limit_login_ip="1/300")
    for _ in range(3):
        response = await client.post(
            LOGIN, json={"identifier": "nobody@example.com", "password": "wrong password!"}
        )
        assert response.status_code == 401
