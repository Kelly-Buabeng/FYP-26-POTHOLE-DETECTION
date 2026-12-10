"""RW-SEC-02: OTP guess limits cannot be reset by requesting new codes; per-phone
send caps (SMS cost abuse)."""

from __future__ import annotations

from datetime import timedelta

import pytest
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession

from rh.core.config import get_settings
from rh.modules.auth.models import OtpCode
from rh.modules.auth.sms import get_sms_sender
from rh.seed import seed_rbac
from tests.factories import FakeSmsSender

PHONE = "+233241119999"


@pytest.fixture
def sms() -> FakeSmsSender:
    return FakeSmsSender()


@pytest.fixture
def app(app: FastAPI, sms: FakeSmsSender) -> FastAPI:
    app.dependency_overrides[get_sms_sender] = lambda: sms
    # Isolate the per-phone (database) limits from the per-IP limiter.
    settings = get_settings().model_copy(
        update={"rate_limit_otp_request_ip": "1000/60", "rate_limit_otp_verify_ip": "1000/60"}
    )
    app.dependency_overrides[get_settings] = lambda: settings
    return app


@pytest.fixture(autouse=True)
async def _rbac(db_session: AsyncSession) -> None:
    await seed_rbac(db_session)


async def _rewind(session: AsyncSession, seconds: int) -> None:
    await session.execute(
        update(OtpCode)
        .where(OtpCode.phone == PHONE)
        .values(created_at=OtpCode.created_at - timedelta(seconds=seconds))
    )


def _wrong(code: str) -> str:
    return f"{(int(code) + 1) % 1_000_000:06d}"


async def test_new_codes_do_not_reset_the_failed_attempt_budget(
    client: AsyncClient, db_session: AsyncSession, sms: FakeSmsSender
) -> None:
    """Before the fix every new code (one per 60 s) came with 5 fresh guesses, i.e.
    7,200 guesses/day against one phone. Now at most OTP_MAX_FAILED_PER_WINDOW (10)
    wrong codes per phone per window, counted across codes."""
    for _ in range(2):
        assert (
            await client.post("/api/v1/auth/otp/request", json={"phone": PHONE})
        ).status_code == 202
        code = sms.last_code(PHONE)
        for _ in range(5):
            await client.post(
                "/api/v1/auth/otp/verify", json={"phone": PHONE, "code": _wrong(code)}
            )
        await _rewind(db_session, 61)

    # 10 wrong codes so far. A third code is still sent (send cap is 5/hour) ...
    assert (await client.post("/api/v1/auth/otp/request", json={"phone": PHONE})).status_code == 202
    code = sms.last_code(PHONE)
    # ... but no further guess is evaluated, not even the right one.
    wrong = await client.post(
        "/api/v1/auth/otp/verify", json={"phone": PHONE, "code": _wrong(code)}
    )
    assert wrong.status_code == 429, wrong.text
    assert wrong.json()["error"]["code"] == "OTP_ATTEMPTS_EXCEEDED"
    right = await client.post("/api/v1/auth/otp/verify", json={"phone": PHONE, "code": code})
    assert right.status_code == 429, right.text

    # Once the window has passed the phone can sign in again.
    await _rewind(db_session, 3600)
    assert (await client.post("/api/v1/auth/otp/request", json={"phone": PHONE})).status_code == 202
    response = await client.post(
        "/api/v1/auth/otp/verify", json={"phone": PHONE, "code": sms.last_code(PHONE)}
    )
    assert response.status_code == 200, response.text


async def test_sends_per_phone_are_capped_per_window(
    client: AsyncClient, db_session: AsyncSession, sms: FakeSmsSender
) -> None:
    statuses = []
    for _ in range(6):  # default: 5 codes per phone per hour
        statuses.append(
            (await client.post("/api/v1/auth/otp/request", json={"phone": PHONE})).status_code
        )
        await _rewind(db_session, 61)  # always past the 60 s resend gap
    assert statuses == [202] * 5 + [429]
    assert len(sms.messages) == 5


async def test_send_cap_resets_after_the_window(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    for _ in range(5):
        assert (
            await client.post("/api/v1/auth/otp/request", json={"phone": PHONE})
        ).status_code == 202
        await _rewind(db_session, 61)
    await _rewind(db_session, 3600)
    response = await client.post("/api/v1/auth/otp/request", json={"phone": PHONE})
    assert response.status_code == 202, response.text
