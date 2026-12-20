"""Backend vs web audit, work package 5: email verification, password reset and staff
invitations (F-09, F-10, decision 7).

Requests replay the web's entry steps (``authentication/entry-fields.tsx``): an email,
a 6-digit code and a new password. Email goes through a fake provider here.
"""

from __future__ import annotations

import re
import uuid
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from rh.core.config import Settings, get_settings
from rh.modules.accounts.email import EmailMessage, get_email_sender
from rh.modules.accounts.models import AccountCode
from rh.modules.agencies.models import AgencyMembership
from rh.modules.users.models import User
from rh.seed import seed_rbac
from tests.factories import auth_headers, create_agency, create_user

AUTH = "/api/v1/auth"
INVITES = "/api/v1/web/staff-invitations"
# Passwords as named constants (secret scanners flag inline `password=` literals).
FIRST_SECRET = "Kwame-Nkrumah-Circle-9"
NEW_SECRET = "Violet-Tractor-Seventeen-4"
COMMON_SECRET = "password123"
SHORT_SECRET = "short1"
WRONG_CODE = "000000"


class FakeEmail:
    def __init__(self) -> None:
        self.sent: list[EmailMessage] = []

    async def send(self, message: EmailMessage) -> None:
        self.sent.append(message)

    def last_code(self, to: str) -> str:
        message = next(m for m in reversed(self.sent) if m.to == to)
        found = re.search(r"\b(\d{6})\b", message.body)
        assert found, message.body
        return found.group(1)


@pytest.fixture
def mailbox(app: FastAPI) -> Iterator[FakeEmail]:
    fake = FakeEmail()
    app.dependency_overrides[get_email_sender] = lambda: fake
    yield fake


@pytest.fixture(autouse=True)
async def _rbac(db_session: AsyncSession) -> None:
    await seed_rbac(db_session)


def with_settings(app: FastAPI, **overrides: object) -> Settings:
    settings = get_settings().model_copy(update=overrides)
    app.dependency_overrides[get_settings] = lambda: settings
    return settings


def code(response: Any) -> str:
    return str(response.json()["error"]["code"])


async def sign_up(client: AsyncClient, email: str) -> dict[str, Any]:
    """The web's sign-up: email and password only."""
    response = await client.post(
        f"{AUTH}/register", json={"email": email, "password": FIRST_SECRET}
    )
    assert response.status_code == 201, response.text
    return dict(response.json())


# ----------------------------------------------------------------------------- verification


async def test_email_verification_flow(
    client: AsyncClient, db_session: AsyncSession, mailbox: FakeEmail
) -> None:
    email = "ama@example.test"
    signed_up = await sign_up(client, email)
    assert signed_up["user"]["is_verified"] is False

    sent = await client.post(
        f"{AUTH}/email-verification/request", json={"email": "Ama@Example.test"}
    )
    assert sent.status_code == 202 and sent.json() == {"status": "accepted"}
    the_code = mailbox.last_code(email)

    wrong = await client.post(
        f"{AUTH}/email-verification/confirm", json={"email": email, "code": WRONG_CODE}
    )
    assert wrong.status_code == 400 and code(wrong) == "INVALID_CODE"
    ok = await client.post(
        f"{AUTH}/email-verification/confirm", json={"email": email, "code": the_code}
    )
    assert ok.status_code == 200 and ok.json() == {"status": "verified"}
    user = await db_session.scalar(select(User).where(User.email == email))
    assert user is not None and user.email_verified_at is not None and user.is_verified

    reused = await client.post(
        f"{AUTH}/email-verification/confirm", json={"email": email, "code": the_code}
    )
    assert reused.status_code == 400
    # Already verified: no new email, same answer.
    again = await client.post(f"{AUTH}/email-verification/request", json={"email": email})
    assert again.status_code == 202 and len(mailbox.sent) == 1


async def test_requests_do_not_reveal_accounts(client: AsyncClient, mailbox: FakeEmail) -> None:
    await sign_up(client, "kofi@example.test")
    for path in ("email-verification/request", "password/forgot"):
        known = await client.post(f"{AUTH}/{path}", json={"email": "kofi@example.test"})
        unknown = await client.post(f"{AUTH}/{path}", json={"email": "nobody@example.test"})
        assert known.status_code == unknown.status_code == 202
        assert known.json() == unknown.json()
    assert {m.to for m in mailbox.sent} == {"kofi@example.test"}
    nobody = await client.post(
        f"{AUTH}/password/reset",
        json={"email": "nobody@example.test", "code": WRONG_CODE, "password": NEW_SECRET},
    )
    assert nobody.status_code == 400 and code(nobody) == "INVALID_CODE"


async def test_code_dies_after_max_attempts(
    client: AsyncClient, app: FastAPI, mailbox: FakeEmail
) -> None:
    with_settings(app, account_code_max_attempts=3)
    email = "esi@example.test"
    await sign_up(client, email)
    await client.post(f"{AUTH}/email-verification/request", json={"email": email})
    the_code = mailbox.last_code(email)
    for _ in range(3):
        await client.post(
            f"{AUTH}/email-verification/confirm", json={"email": email, "code": WRONG_CODE}
        )
    late = await client.post(
        f"{AUTH}/email-verification/confirm", json={"email": email, "code": the_code}
    )
    assert late.status_code == 400


async def test_new_request_replaces_code_and_failures_span_codes(
    client: AsyncClient, app: FastAPI, mailbox: FakeEmail
) -> None:
    with_settings(app, rate_limit_account_failures_email="4/3600")
    email = "yaw@example.test"
    await sign_up(client, email)
    await client.post(f"{AUTH}/email-verification/request", json={"email": email})
    first = mailbox.last_code(email)
    await client.post(f"{AUTH}/email-verification/request", json={"email": email})
    second = mailbox.last_code(email)
    if first != second:
        old = await client.post(
            f"{AUTH}/email-verification/confirm", json={"email": email, "code": first}
        )
        assert old.status_code == 400
    for _ in range(4):
        await client.post(
            f"{AUTH}/email-verification/confirm", json={"email": email, "code": WRONG_CODE}
        )
    await client.post(f"{AUTH}/email-verification/request", json={"email": email})
    blocked = await client.post(
        f"{AUTH}/email-verification/confirm",
        json={"email": email, "code": mailbox.last_code(email)},
    )
    assert blocked.status_code == 429 and code(blocked) == "RATE_LIMITED"


async def test_expired_code(
    client: AsyncClient, db_session: AsyncSession, mailbox: FakeEmail
) -> None:
    email = "abena@example.test"
    await sign_up(client, email)
    await client.post(f"{AUTH}/email-verification/request", json={"email": email})
    await db_session.execute(
        update(AccountCode)
        .where(AccountCode.email == email)
        .values(expires_at=datetime.now(UTC) - timedelta(seconds=1))
    )
    expired = await client.post(
        f"{AUTH}/email-verification/confirm",
        json={"email": email, "code": mailbox.last_code(email)},
    )
    assert expired.status_code == 400


async def test_request_rate_limit_per_address(
    client: AsyncClient, app: FastAPI, mailbox: FakeEmail
) -> None:
    with_settings(app, rate_limit_account_request_email="2/3600")
    for _ in range(2):
        assert (
            await client.post(f"{AUTH}/password/forgot", json={"email": "x@example.test"})
        ).status_code == 202
    third = await client.post(f"{AUTH}/password/forgot", json={"email": "x@example.test"})
    assert third.status_code == 429 and "retry-after" in third.headers


async def test_console_email_refused_in_production(client: AsyncClient, app: FastAPI) -> None:
    with_settings(app, environment="production")
    response = await client.post(f"{AUTH}/password/forgot", json={"email": "x@example.test"})
    assert response.status_code == 503 and code(response) == "EMAIL_UNAVAILABLE"


async def test_codes_are_stored_hashed(
    client: AsyncClient, db_session: AsyncSession, mailbox: FakeEmail
) -> None:
    email = "kojo@example.test"
    await sign_up(client, email)
    await client.post(f"{AUTH}/password/forgot", json={"email": email})
    row = await db_session.scalar(select(AccountCode).where(AccountCode.email == email))
    assert row is not None and mailbox.last_code(email) not in row.code_hash
    assert len(row.code_hash) == 64


# ----------------------------------------------------------------------------- password reset


async def test_password_reset_flow(
    client: AsyncClient, db_session: AsyncSession, mailbox: FakeEmail
) -> None:
    email = "akua@example.test"
    signed_up = await sign_up(client, email)
    old_access = signed_up["access_token"]
    old_refresh = signed_up["refresh_token"]
    await client.post(f"{AUTH}/password/forgot", json={"email": email})
    the_code = mailbox.last_code(email)

    short = await client.post(
        f"{AUTH}/password/reset", json={"email": email, "code": the_code, "password": SHORT_SECRET}
    )
    assert short.status_code == 422 and code(short) == "VALIDATION_ERROR"
    breached = await client.post(
        f"{AUTH}/password/reset",
        json={"email": email, "code": the_code, "password": COMMON_SECRET},
    )
    assert breached.status_code == 422 and code(breached) == "PASSWORD_BREACHED"

    # A refused password leaves the code usable.
    ok = await client.post(
        f"{AUTH}/password/reset", json={"email": email, "code": the_code, "password": NEW_SECRET}
    )
    assert ok.status_code == 200 and ok.json() == {"status": "password_reset"}

    # Signed out everywhere.
    me = await client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {old_access}"})
    assert me.status_code == 401
    refresh = await client.post(f"{AUTH}/refresh", json={"refresh_token": old_refresh})
    assert refresh.status_code == 401
    old_login = await client.post(
        f"{AUTH}/login", json={"identifier": email, "password": FIRST_SECRET}
    )
    assert old_login.status_code == 401
    new_login = await client.post(
        f"{AUTH}/login", json={"identifier": email, "password": NEW_SECRET}
    )
    assert new_login.status_code == 200
    reused = await client.post(
        f"{AUTH}/password/reset", json={"email": email, "code": the_code, "password": NEW_SECRET}
    )
    assert reused.status_code == 400


async def test_staff_reset_still_needs_two_step_login(
    client: AsyncClient, db_session: AsyncSession, mailbox: FakeEmail
) -> None:
    email = "officer@example.test"
    await create_user(db_session, roles=["authority_officer"], email=email, password=FIRST_SECRET)
    await client.post(f"{AUTH}/password/forgot", json={"email": email})
    reset = await client.post(
        f"{AUTH}/password/reset",
        json={"email": email, "code": mailbox.last_code(email), "password": NEW_SECRET},
    )
    assert reset.status_code == 200
    login = await client.post(f"{AUTH}/login", json={"identifier": email, "password": NEW_SECRET})
    assert login.status_code == 200 and login.json()["mfa_required"] is True
    assert "access_token" not in login.json()


async def test_disabled_account_gets_no_reset(
    client: AsyncClient, db_session: AsyncSession, mailbox: FakeEmail
) -> None:
    await create_user(db_session, email="gone@example.test", is_active=False)
    response = await client.post(f"{AUTH}/password/forgot", json={"email": "gone@example.test"})
    assert response.status_code == 202 and mailbox.sent == []


# ----------------------------------------------------------------------------- invitations


async def admin_and_agency(db: AsyncSession) -> tuple[User, Any, Any]:
    admin = await create_user(db, roles=["administrator"])
    agency, team = await create_agency(db)
    return admin, agency, team


async def test_invitation_flow(
    client: AsyncClient, db_session: AsyncSession, mailbox: FakeEmail
) -> None:
    admin, agency, team = await admin_and_agency(db_session)
    email = "new.officer@example.test"
    created = await client.post(
        INVITES,
        json={
            "email": email,
            "role": "authority_officer",
            "agencyId": str(agency.id),
            "teamId": str(team.id),
            "fullName": "Efua Owusu",
        },
        headers=auth_headers(admin),
    )
    assert created.status_code == 201, created.text
    body = created.json()
    assert body["status"] == "pending" and body["email"] == email and "code" not in body
    the_code = mailbox.last_code(email)

    wrong = await client.post(
        f"{AUTH}/invitations/check", json={"email": email, "code": WRONG_CODE}
    )
    assert wrong.status_code == 400
    valid = await client.post(f"{AUTH}/invitations/check", json={"email": email, "code": the_code})
    assert valid.status_code == 200 and valid.json() == {"status": "valid"}

    breached = await client.post(
        f"{AUTH}/invitations/accept",
        json={"email": email, "code": the_code, "password": COMMON_SECRET},
    )
    assert breached.status_code == 422 and code(breached) == "PASSWORD_BREACHED"
    accepted = await client.post(
        f"{AUTH}/invitations/accept",
        json={"email": email, "code": the_code, "password": NEW_SECRET},
    )
    assert accepted.status_code == 200, accepted.text
    challenge = accepted.json()
    assert challenge["mfa_required"] is True and challenge["mfa_stage"] == "enroll"
    assert "access_token" not in challenge

    user = await db_session.scalar(select(User).where(User.email == email))
    assert user is not None and user.role_codes == {"authority_officer"}
    assert user.full_name == "Efua Owusu" and user.email_verified_at is not None
    membership = await db_session.scalar(
        select(AgencyMembership).where(AgencyMembership.user_id == user.id)
    )
    assert membership is not None and membership.agency_id == agency.id
    assert membership.team_id == team.id

    login = await client.post(f"{AUTH}/login", json={"identifier": email, "password": NEW_SECRET})
    assert login.json()["mfa_stage"] == "enroll"
    again = await client.post(
        f"{AUTH}/invitations/accept",
        json={"email": email, "code": the_code, "password": NEW_SECRET},
    )
    assert again.status_code == 400


@pytest.mark.parametrize(
    ("change", "status", "error"),
    [
        ({"role": "administrator"}, 422, "VALIDATION_ERROR"),
        ({"role": "citizen"}, 422, "VALIDATION_ERROR"),
        ({"organizationId": str(uuid.uuid4())}, 422, "VALIDATION_ERROR"),
        ({"agency_id": str(uuid.uuid4())}, 422, "VALIDATION_ERROR"),
        ({"agencyId": str(uuid.uuid4())}, 422, "VALIDATION_ERROR"),
        ({"email": "x" * 400 + "@example.test"}, 422, "VALIDATION_ERROR"),
    ],
)
async def test_bad_invitations(
    client: AsyncClient,
    db_session: AsyncSession,
    mailbox: FakeEmail,
    change: dict[str, Any],
    status: int,
    error: str,
) -> None:
    admin, agency, _team = await admin_and_agency(db_session)
    body = {"email": "p@example.test", "role": "supervisor", "agencyId": str(agency.id), **change}
    response = await client.post(INVITES, json=body, headers=auth_headers(admin))
    assert response.status_code == status, response.text
    assert code(response) == error
    assert mailbox.sent == []


async def test_invitation_permissions_and_conflicts(
    client: AsyncClient, db_session: AsyncSession, mailbox: FakeEmail
) -> None:
    admin, agency, _team = await admin_and_agency(db_session)
    _other, other_team = await create_agency(db_session)
    supervisor = await create_user(db_session, roles=["supervisor"])
    body = {"email": "p@example.test", "role": "supervisor", "agencyId": str(agency.id)}

    denied = await client.post(INVITES, json=body, headers=auth_headers(supervisor))
    assert denied.status_code == 403
    taken = await client.post(
        INVITES, json={**body, "email": supervisor.email}, headers=auth_headers(admin)
    )
    assert taken.status_code == 409 and code(taken) == "EMAIL_TAKEN"
    wrong_team = await client.post(
        INVITES, json={**body, "teamId": str(other_team.id)}, headers=auth_headers(admin)
    )
    assert wrong_team.status_code == 422
    anonymous = await client.post(INVITES, json=body)
    assert anonymous.status_code == 401


async def test_resend_and_revoke(
    client: AsyncClient, db_session: AsyncSession, mailbox: FakeEmail
) -> None:
    admin, agency, _team = await admin_and_agency(db_session)
    email = "s@example.test"
    created = await client.post(
        INVITES,
        json={"email": email, "role": "supervisor", "agencyId": str(agency.id)},
        headers=auth_headers(admin),
    )
    first_code = mailbox.last_code(email)
    resent = await client.post(
        f"{INVITES}/{created.json()['id']}/resend", headers=auth_headers(admin)
    )
    assert resent.status_code == 200 and resent.json()["id"] != created.json()["id"]
    second_code = mailbox.last_code(email)
    if first_code != second_code:
        stale = await client.post(
            f"{AUTH}/invitations/check", json={"email": email, "code": first_code}
        )
        assert stale.status_code == 400
    closed = await client.post(
        f"{INVITES}/{created.json()['id']}/revoke", headers=auth_headers(admin)
    )
    assert closed.status_code == 409 and code(closed) == "INVITATION_CLOSED"

    revoked = await client.post(
        f"{INVITES}/{resent.json()['id']}/revoke", headers=auth_headers(admin)
    )
    assert revoked.status_code == 200 and revoked.json()["status"] == "revoked"
    dead = await client.post(
        f"{AUTH}/invitations/check", json={"email": email, "code": second_code}
    )
    assert dead.status_code == 400
    missing = await client.post(f"{INVITES}/{uuid.uuid4()}/revoke", headers=auth_headers(admin))
    assert missing.status_code == 404
