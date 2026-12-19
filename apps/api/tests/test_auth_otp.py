"""POST /auth/otp/request and /auth/otp/verify, the SMS sender and OTP hashing."""

from __future__ import annotations

import logging
from datetime import timedelta

import pytest
from fastapi import FastAPI
from httpx import AsyncClient
from pydantic import ValidationError
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from rh.core.config import Settings
from rh.core.errors import ServiceUnavailableError
from rh.modules.audit.models import AuditLog
from rh.modules.auth import otp
from rh.modules.auth.models import OtpCode
from rh.modules.auth.sms import (
    ArkeselSmsSender,
    ConsoleSmsSender,
    HubtelSmsSender,
    get_sms_sender,
    mask_phone,
)
from rh.modules.users.models import User
from rh.seed import seed_rbac
from tests.factories import FakeSmsSender, create_user

PHONE = "+233241112233"


@pytest.fixture
def sms() -> FakeSmsSender:
    return FakeSmsSender()


@pytest.fixture
def app(app: FastAPI, sms: FakeSmsSender) -> FastAPI:
    app.dependency_overrides[get_sms_sender] = lambda: sms
    return app


@pytest.fixture(autouse=True)
async def _rbac(db_session: AsyncSession) -> None:
    await seed_rbac(db_session)


async def _request(client: AsyncClient, phone: str = PHONE):
    return await client.post("/api/v1/auth/otp/request", json={"phone": phone})


async def _verify(client: AsyncClient, code: str, phone: str = PHONE):
    return await client.post("/api/v1/auth/otp/verify", json={"phone": phone, "code": code})


async def _rewind(session: AsyncSession, seconds: int) -> None:
    """Pretend every OTP for PHONE was sent ``seconds`` earlier."""
    await session.execute(
        update(OtpCode)
        .where(OtpCode.phone == PHONE)
        .values(created_at=OtpCode.created_at - timedelta(seconds=seconds))
    )


async def test_request_sends_code_and_stores_only_a_hash(
    client: AsyncClient, db_session: AsyncSession, sms: FakeSmsSender
) -> None:
    response = await _request(client, "+233 24 111 2233")
    assert response.status_code == 202, response.text
    assert response.json() == {"expires_in": 300, "resend_after": 60}

    code = sms.last_code(PHONE)
    assert len(code) == 6
    row = await db_session.scalar(select(OtpCode).where(OtpCode.phone == PHONE))
    assert row is not None
    assert code not in row.code_hash
    assert row.code_hash == otp.hash_code(PHONE, "login", code)
    assert row.attempts == 0


async def test_resend_is_rate_limited(
    client: AsyncClient, db_session: AsyncSession, sms: FakeSmsSender
) -> None:
    assert (await _request(client)).status_code == 202
    second = await _request(client)
    assert second.status_code == 429
    assert second.json()["error"]["code"] == "OTP_RATE_LIMITED"
    assert 1 <= int(second.headers["retry-after"]) <= 60
    assert len(sms.messages) == 1

    # Other phones are not affected.
    assert (await _request(client, "+233241112299")).status_code == 202


async def test_new_code_after_cooldown_invalidates_old_one(
    client: AsyncClient, db_session: AsyncSession, sms: FakeSmsSender
) -> None:
    await _request(client)
    old_code = sms.last_code()
    await _rewind(db_session, 61)
    assert (await _request(client)).status_code == 202
    new_code = sms.last_code()
    if old_code != new_code:
        bad = await _verify(client, old_code)
        assert bad.status_code == 400
        assert bad.json()["error"]["code"] == "OTP_INVALID"
    assert (await _verify(client, new_code)).status_code == 200


async def test_verify_new_phone_creates_verified_citizen(
    client: AsyncClient, db_session: AsyncSession, sms: FakeSmsSender
) -> None:
    await _request(client)
    response = await _verify(client, sms.last_code())
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["is_new_user"] is True
    assert data["user"]["phone"] == PHONE
    assert data["user"]["email"] is None
    assert data["user"]["roles"] == ["citizen"]
    assert data["user"]["is_verified"] is True
    assert data["access_token"] and data["refresh_token"]

    user = await db_session.scalar(select(User).where(User.phone == PHONE))
    assert user is not None and user.phone_verified_at is not None
    assert user.password_hash is None
    entry = await db_session.scalar(select(AuditLog).where(AuditLog.action == "auth.register"))
    assert entry is not None and entry.details == {"method": "otp"}

    # The code is single use.
    again = await _verify(client, sms.last_code())
    assert again.status_code == 400
    assert again.json()["error"]["code"] == "OTP_EXPIRED"


async def test_verify_existing_phone_logs_in(
    client: AsyncClient, db_session: AsyncSession, sms: FakeSmsSender
) -> None:
    existing = await create_user(db_session, phone=PHONE, is_verified=False)
    await _request(client)
    response = await _verify(client, sms.last_code())
    assert response.status_code == 200
    data = response.json()
    assert data["is_new_user"] is False
    assert data["user"]["id"] == str(existing.id)
    assert data["user"]["is_verified"] is True
    entry = await db_session.scalar(select(AuditLog).where(AuditLog.action == "auth.login"))
    assert entry is not None and entry.details == {"method": "otp"}


async def test_wrong_codes_then_lockout(
    client: AsyncClient, db_session: AsyncSession, sms: FakeSmsSender
) -> None:
    await _request(client)
    code = sms.last_code()
    wrong = "000000" if code != "000000" else "111111"
    for remaining in (4, 3, 2, 1):
        response = await _verify(client, wrong)
        assert response.status_code == 400
        error = response.json()["error"]
        assert error["code"] == "OTP_INVALID"
        assert error["details"][0]["message"] == f"{remaining} attempt(s) left."
    fifth = await _verify(client, wrong)
    assert fifth.status_code == 429
    assert fifth.json()["error"]["code"] == "OTP_ATTEMPTS_EXCEEDED"

    # Even the right code no longer works.
    right = await _verify(client, code)
    assert right.status_code == 429
    assert right.json()["error"]["code"] == "OTP_ATTEMPTS_EXCEEDED"
    row = await db_session.scalar(
        select(OtpCode).where(OtpCode.phone == PHONE).execution_options(populate_existing=True)
    )
    assert row is not None and row.attempts == 5


async def test_expired_code(
    client: AsyncClient, db_session: AsyncSession, sms: FakeSmsSender
) -> None:
    await _request(client)
    await db_session.execute(
        update(OtpCode)
        .where(OtpCode.phone == PHONE)
        .values(expires_at=OtpCode.created_at - timedelta(seconds=1))
    )
    response = await _verify(client, sms.last_code())
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "OTP_EXPIRED"


async def test_verify_without_request(client: AsyncClient) -> None:
    response = await _verify(client, "123456")
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "OTP_EXPIRED"


async def test_verify_disabled_account(
    client: AsyncClient, db_session: AsyncSession, sms: FakeSmsSender
) -> None:
    await create_user(db_session, phone=PHONE, is_active=False)
    await _request(client)
    response = await _verify(client, sms.last_code())
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "ACCOUNT_DISABLED"


@pytest.mark.parametrize(
    "body",
    [
        {"phone": "0241112233", "code": "123456"},
        {"phone": PHONE, "code": "12345"},
        {"phone": PHONE, "code": "12345a"},
        {"phone": PHONE},
    ],
)
async def test_verify_validation(client: AsyncClient, body: dict[str, str]) -> None:
    response = await client.post("/api/v1/auth/otp/verify", json=body)
    assert response.status_code == 422


async def test_unimplemented_provider_is_503(app: FastAPI, client: AsyncClient) -> None:
    app.dependency_overrides[get_sms_sender] = HubtelSmsSender
    response = await _request(client)
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "SMS_UNAVAILABLE"


# ----------------------------------------------------------------------------- units


async def test_console_sender_logs_masked_phone(caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.WARNING, logger="rh.modules.auth.sms"):
        await ConsoleSmsSender().send(PHONE, "Your RoadWatch code is 123456.")
    [record] = caplog.records
    assert "123456" in record.getMessage()
    assert record.sms_to == mask_phone(PHONE)  # type: ignore[attr-defined]
    assert PHONE not in record.sms_to  # type: ignore[attr-defined]


def test_default_sender_is_console(settings: Settings) -> None:
    assert settings.sms_provider == "console"
    assert isinstance(get_sms_sender(settings), ConsoleSmsSender)


def test_console_sms_refused_in_production() -> None:
    prod = Settings(
        environment="production",
        jwt_secret_key="x" * 40,
        data_encryption_key="d" * 40,
        sms_provider="console",
    )
    with pytest.raises(ServiceUnavailableError) as exc_info:
        get_sms_sender(prod)
    assert exc_info.value.code == "SMS_UNAVAILABLE"
    ok = Settings(
        environment="production",
        jwt_secret_key="x" * 40,
        data_encryption_key="d" * 40,
        sms_provider="hubtel",
    )
    assert isinstance(get_sms_sender(ok), HubtelSmsSender)
    arkesel = Settings(sms_provider="arkesel")
    assert isinstance(get_sms_sender(arkesel), ArkeselSmsSender)


def test_unknown_sms_provider_rejected() -> None:
    with pytest.raises(ValidationError):
        Settings(sms_provider="carrier-pigeon")  # type: ignore[arg-type]


def test_otp_hash_is_bound_to_phone_and_purpose() -> None:
    code = otp.generate_code()
    assert len(code) == 6 and code.isdigit()
    digest = otp.hash_code(PHONE, "login", code)
    assert otp.verify_code(PHONE, "login", code, digest)
    assert not otp.verify_code("+233200000000", "login", code, digest)
    assert not otp.verify_code(PHONE, "verify_phone", code, digest)


def test_mask_phone() -> None:
    assert mask_phone("+233241234567") == "+233******567"
    assert mask_phone("+12345") == "******"
