"""Regression tests for the full-codebase audit (docs/security/SECURITY_REVIEW.md,
RW-SEC-14 .. RW-SEC-18). Each test failed against the code before its fix."""

from __future__ import annotations

from datetime import timedelta

import pytest
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from rh.core.config import get_settings
from rh.modules.audit.models import AuditLog
from rh.modules.auth.models import OtpCode
from rh.modules.auth.sms import get_sms_sender
from rh.modules.users.models import User
from rh.seed import seed_admin_user, seed_categories, seed_rbac
from tests.factories import FakeSmsSender, auth_headers, create_user

PASSWORD = "Correct-Horse-9-audit"


@pytest.fixture
def sms() -> FakeSmsSender:
    return FakeSmsSender()


@pytest.fixture
def app(app: FastAPI, sms: FakeSmsSender) -> FastAPI:
    app.dependency_overrides[get_sms_sender] = lambda: sms
    settings = get_settings().model_copy(
        update={
            "rate_limit_otp_request_ip": "1000/60",
            "rate_limit_otp_verify_ip": "1000/60",
            "rate_limit_register_ip": "1000/60",
            "rate_limit_login_ip": "1000/60",
        }
    )
    app.dependency_overrides[get_settings] = lambda: settings
    return app


@pytest.fixture(autouse=True)
async def _reference_data(db_session: AsyncSession) -> None:
    await seed_rbac(db_session)
    await seed_categories(db_session)


# ----------------------------------------------------------------------------- RW-SEC-14


NUL_BODIES = [
    (
        "post",
        "/api/v1/auth/register",
        {"email": "nul@example.com", "password": PASSWORD, "full_name": "a\u0000b"},
    ),
    ("post", "/api/v1/auth/login", {"identifier": "a\u0000b@example.com", "password": PASSWORD}),
]


@pytest.mark.parametrize(("method", "path", "body"), NUL_BODIES)
async def test_nul_bytes_in_public_bodies_are_rejected_not_500(
    client: AsyncClient, method: str, path: str, body: dict[str, object]
) -> None:
    """PostgreSQL cannot store U+0000; before the fix the driver error became a 500."""
    response = await client.request(method, path, json=body)
    assert response.status_code == 422, response.text
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


async def test_nul_bytes_in_authenticated_bodies_are_rejected(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    user = await create_user(db_session, roles=("citizen",))
    headers = auth_headers(user)
    cases = [
        ("patch", "/api/v1/users/me", {"full_name": "x\u0000"}),
        (
            "post",
            "/api/v1/uploads",
            {"filename": "a\u0000.jpg", "content_type": "image/jpeg", "size_bytes": 100},
        ),
        (
            "post",
            "/api/v1/reports",
            {
                "category": "pothole",
                "description": "x\u0000y",
                "location": {"latitude": 5.6, "longitude": -0.2},
            },
        ),
        (
            "post",
            "/api/v1/reports",
            {
                "category": "pothole",
                "client_request_id": "k\u0000",
                "location": {"latitude": 5.6, "longitude": -0.2},
            },
        ),
    ]
    for method, path, body in cases:
        response = await client.request(method, path, json=body, headers=headers)
        assert response.status_code == 422, (path, response.text)


@pytest.mark.parametrize(
    "url",
    [
        "/api/v1/users?search=a%00b",
        "/api/v1/reports?category=a%00b",
        "/api/v1/reports/RW-2026%00",
        "/api/v1/reports/RW-2026%00/history",
    ],
)
async def test_nul_bytes_in_url_are_rejected(
    client: AsyncClient, db_session: AsyncSession, url: str
) -> None:
    admin = await create_user(db_session, roles=("administrator",))
    response = await client.get(url, headers=auth_headers(admin))
    assert response.status_code == 400, response.text
    assert response.json()["error"]["code"] == "BAD_REQUEST"


# ----------------------------------------------------------------------------- RW-SEC-15


async def test_huge_page_number_is_a_validation_error_not_500(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    """page * page_size overflowed PostgreSQL's 64-bit OFFSET."""
    admin = await create_user(db_session, roles=("administrator",))
    for url in ("/api/v1/reports?page=" + "9" * 25, "/api/v1/users?page=" + "9" * 25):
        response = await client.get(url, headers=auth_headers(admin))
        assert response.status_code == 422, response.text


# ----------------------------------------------------------------------------- RW-SEC-16


async def test_unverified_phone_claim_does_not_capture_otp_sign_in(
    client: AsyncClient, db_session: AsyncSession, sms: FakeSmsSender
) -> None:
    """Registration accepts a phone number without verifying it. Before the fix, the real
    owner's SMS sign-in logged them into the squatter's account (and its reports)."""
    phone = "+233241550001"
    squat = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "squatter@example.com",
            "password": PASSWORD,
            "full_name": "Squatter",
            "phone": phone,
        },
    )
    assert squat.status_code == 201
    squatter_id = squat.json()["user"]["id"]

    assert (await client.post("/api/v1/auth/otp/request", json={"phone": phone})).status_code == 202
    verified = await client.post(
        "/api/v1/auth/otp/verify", json={"phone": phone, "code": sms.last_code(phone)}
    )
    assert verified.status_code == 200, verified.text
    owner = verified.json()
    assert owner["user"]["id"] != squatter_id
    assert owner["is_new_user"] is True
    assert owner["user"]["phone"] == phone

    squatter = await db_session.scalar(select(User).where(User.email == "squatter@example.com"))
    assert squatter is not None
    await db_session.refresh(squatter)
    assert squatter.phone is None  # the unverified claim was released
    released = await db_session.scalar(
        select(AuditLog).where(AuditLog.action == "user.phone_released")
    )
    assert released is not None and released.entity_id == squatter_id


async def test_verified_phone_owner_still_signs_into_their_account(
    client: AsyncClient, db_session: AsyncSession, sms: FakeSmsSender
) -> None:
    phone = "+233241550002"
    first = await client.post("/api/v1/auth/otp/request", json={"phone": phone})
    assert first.status_code == 202
    created = await client.post(
        "/api/v1/auth/otp/verify", json={"phone": phone, "code": sms.last_code(phone)}
    )
    user_id = created.json()["user"]["id"]
    # Move past the resend interval so a second code can be requested.
    await db_session.execute(
        update(OtpCode)
        .where(OtpCode.phone == phone)
        .values(created_at=OtpCode.created_at - timedelta(seconds=120))
    )
    assert (await client.post("/api/v1/auth/otp/request", json={"phone": phone})).status_code == 202
    again = await client.post(
        "/api/v1/auth/otp/verify", json={"phone": phone, "code": sms.last_code(phone)}
    )
    assert again.status_code == 200
    assert again.json()["user"]["id"] == user_id
    assert again.json()["is_new_user"] is False


# ----------------------------------------------------------------------------- RW-SEC-17


@pytest.mark.parametrize("role", ["authority_officer", "supervisor", "administrator"])
async def test_staff_accounts_cannot_sign_in_with_sms_only(
    client: AsyncClient, db_session: AsyncSession, sms: FakeSmsSender, role: str
) -> None:
    """Staff sign in with email + password (+ 2FA later). An SMS code alone (SIM swap,
    shared phones) must not open a privileged account."""
    phone = "+233241550010"
    staff = await create_user(
        db_session, roles=(role,), email="staff@example.com", phone=phone, password=PASSWORD
    )
    assert (await client.post("/api/v1/auth/otp/request", json={"phone": phone})).status_code == 202
    response = await client.post(
        "/api/v1/auth/otp/verify", json={"phone": phone, "code": sms.last_code(phone)}
    )
    assert response.status_code == 403, response.text
    assert response.json()["error"]["code"] == "OTP_LOGIN_NOT_ALLOWED"
    assert "access_token" not in response.text
    await db_session.refresh(staff)
    assert staff.phone == phone  # a staff member's phone is never released


# ----------------------------------------------------------------------------- RW-SEC-18


async def test_seed_does_not_promote_an_existing_non_admin_account(
    db_session: AsyncSession,
) -> None:
    """Someone who registered the configured admin email first (as a citizen, with a
    password they know) became an administrator when the seed ran."""
    squatter = await create_user(
        db_session, roles=("citizen",), email="admin@roadwatch.gh", password=PASSWORD
    )
    with pytest.raises(RuntimeError, match="already exists"):
        await seed_admin_user(db_session, "admin@roadwatch.gh", "Seed-Admin-Pass-2026")
    await db_session.refresh(squatter)
    assert squatter.role_codes == {"citizen"}


async def test_seed_admin_is_idempotent_for_the_admin_account(db_session: AsyncSession) -> None:
    first = await seed_admin_user(db_session, "admin@roadwatch.gh", "Seed-Admin-Pass-2026")
    again = await seed_admin_user(db_session, "admin@roadwatch.gh", "Seed-Admin-Pass-2026")
    assert again.id == first.id
    assert "administrator" in again.role_codes
