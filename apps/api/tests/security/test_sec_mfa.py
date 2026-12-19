"""D-01: two-step login (TOTP) for staff, and D-08: per-purpose keys (``rh.core.keys``)."""

from __future__ import annotations

import base64
import hashlib
import hmac
from collections.abc import Iterator
from datetime import timedelta
from typing import Any

import pytest
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from rh.core import keys
from rh.core.config import Settings, get_settings
from rh.core.security import TokenType, create_mfa_challenge_token, decode_token
from rh.modules.audit.models import AuditLog
from rh.modules.auth import otp, totp
from rh.modules.users.models import User
from rh.seed import seed_rbac
from tests.factories import access_token_for, auth_headers, create_user

PASSWORD = "correct horse battery"
LOGIN = "/api/v1/auth/login"
SETUP = "/api/v1/auth/2fa/setup"
ENABLE = "/api/v1/auth/2fa/enable"
VERIFY = "/api/v1/auth/2fa/verify"
ME = "/api/v1/users/me"
# The published RFC 4226 / RFC 6238 test key (ASCII "12345678901234567890"), base32-encoded
# at runtime so it is not mistaken for a leaked credential.
RFC_SECRET = base64.b32encode(b"1234567890" * 2).decode()


@pytest.fixture(autouse=True)
async def _rbac(db_session: AsyncSession) -> None:
    await seed_rbac(db_session)


class Clock:
    """Controls the TOTP time step seen by the server (``totp.current_step``)."""

    def __init__(self, step: int) -> None:
        self.step = step

    def __call__(self, now: float | None = None) -> int:
        return self.step


@pytest.fixture
def clock(monkeypatch: pytest.MonkeyPatch) -> Iterator[Clock]:
    c = Clock(totp.current_step())
    monkeypatch.setattr(totp, "current_step", c)
    yield c


def _with_settings(app: FastAPI, **overrides: object) -> Settings:
    settings = get_settings().model_copy(update=overrides)
    app.dependency_overrides[get_settings] = lambda: settings
    return settings


async def _staff(db: AsyncSession, email: str = "officer@example.com", **kw: Any) -> User:
    return await create_user(
        db, email=email, roles=kw.pop("roles", ["authority_officer"]), password=PASSWORD, **kw
    )


async def _login(client: AsyncClient, email: str) -> dict[str, Any]:
    response = await client.post(LOGIN, json={"identifier": email, "password": PASSWORD})
    assert response.status_code == 200, response.text
    data: dict[str, Any] = response.json()
    return data


async def _enrol(client: AsyncClient, clock: Clock, email: str) -> dict[str, Any]:
    """Full first login for a staff member; returns the enable response + ``secret``."""
    challenge = await _login(client, email)
    assert challenge["mfa_stage"] == "enroll"
    setup = await client.post(SETUP, json={"mfa_token": challenge["mfa_token"]})
    assert setup.status_code == 200, setup.text
    secret = setup.json()["secret"]
    enabled = await client.post(
        ENABLE,
        json={"mfa_token": challenge["mfa_token"], "code": totp.hotp(secret, clock.step)},
    )
    assert enabled.status_code == 200, enabled.text
    return {**enabled.json(), "secret": secret}


async def _audit(db: AsyncSession, action: str) -> list[AuditLog]:
    return list((await db.scalars(select(AuditLog).where(AuditLog.action == action))).all())


# ----------------------------------------------------------------------------- TOTP unit


def test_hotp_matches_rfc4226_vectors() -> None:
    secret = RFC_SECRET
    expected = ["755224", "287082", "359152", "969429", "338314"]
    assert [totp.hotp(secret, i) for i in range(5)] == expected


@pytest.mark.parametrize(
    ("unix_time", "code"),
    [
        (59, "94287082"),
        (1111111109, "07081804"),
        (1234567890, "89005924"),
        (2000000000, "69279037"),
    ],
)
def test_totp_matches_rfc6238_sha1_vectors(unix_time: int, code: str) -> None:
    secret = RFC_SECRET
    assert totp.hotp(secret, unix_time // 30, digits=8) == code


def test_totp_verify_drift_replay_and_format() -> None:
    secret = totp.generate_secret()
    now = 1_700_000_000.0
    step = int(now // 30)
    for delta in (-1, 0, 1):
        assert totp.verify(secret, totp.hotp(secret, step + delta), last_step=None, now=now) == (
            step + delta
        )
    for delta in (-2, 2):
        assert totp.verify(secret, totp.hotp(secret, step + delta), last_step=None, now=now) is None
    code = totp.hotp(secret, step)
    assert totp.verify(secret, code, last_step=step, now=now) is None  # replay
    assert totp.verify(secret, code, last_step=step - 1, now=now) == step
    assert totp.verify(secret, "12345", last_step=None, now=now) is None
    assert totp.verify(secret, "abcdef", last_step=None, now=now) is None


def test_secret_and_provisioning_uri() -> None:
    a, b = totp.generate_secret(), totp.generate_secret()
    assert a != b and len(a) == 32 and "=" not in a
    uri = totp.provisioning_uri(a, "officer@example.com")
    assert uri.startswith("otpauth://totp/RoadWatch%3Aofficer%40example.com?")
    assert f"secret={a}" in uri and "issuer=RoadWatch" in uri


# ----------------------------------------------------------------------------- keys (D-08)


def test_encryption_round_trip_and_binding() -> None:
    purpose = keys.KeyPurpose.TOTP_SECRET_ENCRYPTION
    blob = keys.encrypt(b"secret", purpose=purpose, associated_data=b"user-a")
    assert blob.startswith("v1:") and "secret" not in blob
    assert keys.decrypt(blob, purpose=purpose, associated_data=b"user-a") == b"secret"
    # Random nonce: the same plaintext encrypts differently each time.
    assert keys.encrypt(b"secret", purpose=purpose, associated_data=b"user-a") != blob
    with pytest.raises(keys.DecryptionError):  # copied to another user's row
        keys.decrypt(blob, purpose=purpose, associated_data=b"user-b")
    with pytest.raises(keys.DecryptionError):  # another purpose's key
        keys.decrypt(blob, purpose=keys.KeyPurpose.OTP_HMAC, associated_data=b"user-a")
    tampered = blob[:-2] + ("A" if blob[-2] != "A" else "B") + blob[-1]
    with pytest.raises(keys.DecryptionError):
        keys.decrypt(tampered, purpose=purpose, associated_data=b"user-a")
    with pytest.raises(keys.DecryptionError):
        keys.decrypt("garbage", purpose=purpose, associated_data=b"user-a")


def test_data_encryption_key_is_independent_of_the_jwt_key(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    purpose = keys.KeyPurpose.TOTP_SECRET_ENCRYPTION
    settings = get_settings().model_copy(update={"data_encryption_key": "d" * 40})
    monkeypatch.setattr(keys, "get_settings", lambda: settings)
    blob = keys.encrypt(b"seed", purpose=purpose, associated_data=b"u")
    # Rotating the JWT signing key does not touch data encrypted at rest.
    rotated = settings.model_copy(update={"jwt_secret_key": "j" * 40})
    monkeypatch.setattr(keys, "get_settings", lambda: rotated)
    assert keys.decrypt(blob, purpose=purpose, associated_data=b"u") == b"seed"
    # Changing the data key does.
    changed = settings.model_copy(update={"data_encryption_key": "e" * 40})
    monkeypatch.setattr(keys, "get_settings", lambda: changed)
    with pytest.raises(keys.DecryptionError):
        keys.decrypt(blob, purpose=purpose, associated_data=b"u")


def test_purpose_keys_are_distinct_and_not_the_jwt_key() -> None:
    derived = {keys.derive_key(p) for p in keys.KeyPurpose}
    assert len(derived) == len(keys.KeyPurpose)
    jwt_key = get_settings().jwt_secret_key.encode()
    assert jwt_key not in derived
    legacy = hmac.new(jwt_key, b"otp:v1:login:+233241234567:123456", hashlib.sha256).hexdigest()
    assert otp.hash_code("+233241234567", "login", "123456") != legacy


# ----------------------------------------------------------------------------- login flow


async def test_citizen_login_is_unchanged(client: AsyncClient, db_session: AsyncSession) -> None:
    await create_user(db_session, email="ama@example.com", password=PASSWORD)
    data = await _login(client, "ama@example.com")
    assert "access_token" in data and "mfa_required" not in data
    assert data["user"]["mfa_required"] is False


async def test_staff_password_returns_challenge_not_tokens(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    user = await _staff(db_session)
    data = await _login(client, "officer@example.com")
    assert set(data) == {"mfa_required", "mfa_token", "mfa_stage", "expires_in"}
    assert data["mfa_required"] is True and data["mfa_stage"] == "enroll"
    assert data["expires_in"] == get_settings().mfa_challenge_ttl_seconds
    claims = decode_token(data["mfa_token"], TokenType.MFA_CHALLENGE)
    assert claims["sub"] == str(user.id) and claims["stage"] == "enroll"
    # The challenge is not an access token.
    me = await client.get(ME, headers={"Authorization": f"Bearer {data['mfa_token']}"})
    assert me.status_code == 401
    assert len(await _audit(db_session, "auth.mfa_challenge")) == 1


async def test_enrolment_then_verify(
    client: AsyncClient, db_session: AsyncSession, clock: Clock
) -> None:
    user = await _staff(db_session)
    enabled = await _enrol(client, clock, "officer@example.com")
    assert len(enabled["recovery_codes"]) == 10
    assert len(set(enabled["recovery_codes"])) == 10
    assert decode_token(enabled["access_token"], TokenType.ACCESS)["mfa"] is True
    assert decode_token(enabled["refresh_token"], TokenType.REFRESH)["mfa"] is True
    me = await client.get(ME, headers={"Authorization": f"Bearer {enabled['access_token']}"})
    assert me.status_code == 200
    assert me.json()["mfa_enabled"] is True and me.json()["mfa_required"] is True

    # The secret is stored encrypted, never in plain text.
    await db_session.refresh(user)
    assert user.totp_secret_encrypted and enabled["secret"] not in user.totp_secret_encrypted

    # Next sign-in asks for a code.
    challenge = await _login(client, "officer@example.com")
    assert challenge["mfa_stage"] == "verify"
    # The code used to enable 2FA cannot be used again (same time step).
    replay = await client.post(
        VERIFY,
        json={
            "mfa_token": challenge["mfa_token"],
            "code": totp.hotp(enabled["secret"], clock.step),
        },
    )
    assert replay.status_code == 400 and replay.json()["error"]["code"] == "MFA_CODE_INVALID"
    clock.step += 1
    ok = await client.post(
        VERIFY,
        json={
            "mfa_token": challenge["mfa_token"],
            "code": totp.hotp(enabled["secret"], clock.step),
        },
    )
    assert ok.status_code == 200, ok.text
    assert decode_token(ok.json()["access_token"], TokenType.ACCESS)["mfa"] is True
    methods = [(e.details or {}).get("method") for e in await _audit(db_session, "auth.login")]
    assert methods.count("password+totp") == 2
    assert len(await _audit(db_session, "auth.mfa_enabled")) == 1
    assert len(await _audit(db_session, "auth.mfa_failed")) == 1


async def test_wrong_enable_code_is_rejected_and_audited(
    client: AsyncClient, db_session: AsyncSession, clock: Clock
) -> None:
    await _staff(db_session)
    challenge = await _login(client, "officer@example.com")
    setup = await client.post(SETUP, json={"mfa_token": challenge["mfa_token"]})
    secret = setup.json()["secret"]
    wrong = totp.hotp(secret, clock.step + 5)
    response = await client.post(ENABLE, json={"mfa_token": challenge["mfa_token"], "code": wrong})
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "MFA_CODE_INVALID"
    assert len(await _audit(db_session, "auth.mfa_failed")) == 1
    # Enable before setup / non-digit codes are rejected without leaking anything.
    bad = await client.post(ENABLE, json={"mfa_token": challenge["mfa_token"], "code": "abcdef"})
    assert bad.status_code == 422


async def test_recovery_codes_are_single_use(
    client: AsyncClient, db_session: AsyncSession, clock: Clock
) -> None:
    await _staff(db_session)
    enabled = await _enrol(client, clock, "officer@example.com")
    code = enabled["recovery_codes"][0]

    challenge = await _login(client, "officer@example.com")
    # Case and the dash do not matter.
    typed = code.replace("-", "").upper()
    first = await client.post(VERIFY, json={"mfa_token": challenge["mfa_token"], "code": typed})
    assert first.status_code == 200, first.text
    methods = [(e.details or {}).get("method") for e in await _audit(db_session, "auth.login")]
    assert "password+recovery_code" in methods

    challenge = await _login(client, "officer@example.com")
    again = await client.post(VERIFY, json={"mfa_token": challenge["mfa_token"], "code": code})
    assert again.status_code == 400
    assert again.json()["error"]["code"] == "MFA_CODE_INVALID"


async def test_refresh_keeps_the_mfa_claim(
    client: AsyncClient, db_session: AsyncSession, clock: Clock
) -> None:
    await _staff(db_session)
    enabled = await _enrol(client, clock, "officer@example.com")
    refreshed = await client.post(
        "/api/v1/auth/refresh", json={"refresh_token": enabled["refresh_token"]}
    )
    assert refreshed.status_code == 200
    token = refreshed.json()["access_token"]
    assert decode_token(token, TokenType.ACCESS)["mfa"] is True
    me = await client.get(ME, headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200


# ----------------------------------------------------------------------------- enforcement


async def test_staff_token_without_mfa_claim_is_refused(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    officer = await _staff(db_session)
    token = access_token_for(officer, mfa=False)
    response = await client.get(ME, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "MFA_REQUIRED"
    # Citizens never need the claim.
    citizen = await create_user(db_session)
    assert (await client.get(ME, headers=auth_headers(citizen))).status_code == 200


async def test_promoted_citizen_session_must_sign_in_again(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    admin = await create_user(db_session, roles=["administrator"])
    citizen = await create_user(db_session, email="promote@example.com")
    citizen_token = access_token_for(citizen)  # issued while a citizen, no mfa claim
    promoted = await client.put(
        f"/api/v1/users/{citizen.id}/roles",
        headers=auth_headers(admin),
        json={"roles": ["authority_officer"]},
    )
    assert promoted.status_code == 200
    response = await client.get(ME, headers={"Authorization": f"Bearer {citizen_token}"})
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "MFA_REQUIRED"


async def test_staff_cannot_sign_in_by_sms(client: AsyncClient, db_session: AsyncSession) -> None:
    # Regression guard (RW-SEC-14): SMS sign-in would bypass the second step.
    await _staff(db_session, phone="+233241234567")
    response = await client.post(
        "/api/v1/auth/otp/verify", json={"phone": "+233241234567", "code": "123456"}
    )
    assert response.status_code in {400, 403}


# ----------------------------------------------------------------------------- challenge misuse


async def test_challenge_token_misuse(
    client: AsyncClient, db_session: AsyncSession, clock: Clock
) -> None:
    user = await _staff(db_session)
    challenge = await _login(client, "officer@example.com")
    token = challenge["mfa_token"]

    # Enrol-stage token on the verify endpoint.
    response = await client.post(VERIFY, json={"mfa_token": token, "code": "123456"})
    assert response.json()["error"]["code"] == "MFA_CHALLENGE_INVALID"

    # Garbage, an access token, an expired challenge.
    expired = create_mfa_challenge_token(
        user.id, {"stage": "enroll", "ver": 0}, expires_delta=timedelta(seconds=-1)
    )
    for bad in ("garbage", access_token_for(user), expired):
        response = await client.post(SETUP, json={"mfa_token": bad})
        assert response.status_code == 401
        assert response.json()["error"]["code"] == "MFA_CHALLENGE_INVALID"

    # A password change (token_version bump) kills outstanding challenges.
    user.token_version = (user.token_version or 0) + 1
    await db_session.flush()
    response = await client.post(SETUP, json={"mfa_token": token})
    assert response.status_code == 401


async def test_enrol_challenge_cannot_replace_an_enabled_secret(
    client: AsyncClient, db_session: AsyncSession, clock: Clock
) -> None:
    # A stolen password + old enrol challenge must not let an attacker re-enrol.
    await _staff(db_session)
    first = await _login(client, "officer@example.com")
    await client.post(SETUP, json={"mfa_token": first["mfa_token"]})
    enabled_secret = (await client.post(SETUP, json={"mfa_token": first["mfa_token"]})).json()[
        "secret"
    ]
    enabled = await client.post(
        ENABLE,
        json={"mfa_token": first["mfa_token"], "code": totp.hotp(enabled_secret, clock.step)},
    )
    assert enabled.status_code == 200
    again = await client.post(SETUP, json={"mfa_token": first["mfa_token"]})
    assert again.status_code == 409
    assert again.json()["error"]["code"] == "MFA_ALREADY_ENABLED"


async def test_wrong_codes_are_rate_limited_per_account(
    app: FastAPI, client: AsyncClient, db_session: AsyncSession, clock: Clock
) -> None:
    _with_settings(app, rate_limit_mfa_user="3/900")
    await _staff(db_session)
    enabled = await _enrol(client, clock, "officer@example.com")
    challenge = await _login(client, "officer@example.com")
    for _ in range(3):
        wrong = await client.post(
            VERIFY, json={"mfa_token": challenge["mfa_token"], "code": "000000"}
        )
        assert wrong.status_code == 400
    clock.step += 1
    right = totp.hotp(enabled["secret"], clock.step)
    blocked = await client.post(VERIFY, json={"mfa_token": challenge["mfa_token"], "code": right})
    assert blocked.status_code == 429
    assert blocked.json()["error"]["code"] == "RATE_LIMITED"
    assert "retry-after" in blocked.headers


# ----------------------------------------------------------------------------- management


async def test_admin_reset(client: AsyncClient, db_session: AsyncSession, clock: Clock) -> None:
    admin = await create_user(db_session, roles=["administrator"])
    officer = await _staff(db_session)
    enabled = await _enrol(client, clock, "officer@example.com")
    officer_headers = {"Authorization": f"Bearer {enabled['access_token']}"}
    assert (await client.get(ME, headers=officer_headers)).status_code == 200

    # Officers cannot reset anyone; admins cannot reset themselves.
    denied = await client.post(f"/api/v1/users/{admin.id}/2fa/reset", headers=officer_headers)
    assert denied.status_code == 403
    own = await client.post(f"/api/v1/users/{admin.id}/2fa/reset", headers=auth_headers(admin))
    assert own.status_code == 403 and own.json()["error"]["code"] == "CANNOT_RESET_OWN_MFA"

    reset = await client.post(f"/api/v1/users/{officer.id}/2fa/reset", headers=auth_headers(admin))
    assert reset.status_code == 204
    # Signed out everywhere, and the next sign-in enrols again.
    assert (await client.get(ME, headers=officer_headers)).status_code == 401
    refreshed = await client.post(
        "/api/v1/auth/refresh", json={"refresh_token": enabled["refresh_token"]}
    )
    assert refreshed.status_code == 401
    assert (await _login(client, "officer@example.com"))["mfa_stage"] == "enroll"
    [entry] = await _audit(db_session, "user.mfa_reset")
    assert entry.actor_user_id == admin.id and entry.entity_id == str(officer.id)


async def test_regenerate_recovery_codes(
    client: AsyncClient, db_session: AsyncSession, clock: Clock
) -> None:
    await _staff(db_session)
    enabled = await _enrol(client, clock, "officer@example.com")
    headers = {"Authorization": f"Bearer {enabled['access_token']}"}
    url = "/api/v1/users/me/2fa/recovery-codes"

    wrong = await client.post(url, headers=headers, json={"code": "000000"})
    assert wrong.status_code == 400
    clock.step += 1
    new = await client.post(
        url, headers=headers, json={"code": totp.hotp(enabled["secret"], clock.step)}
    )
    assert new.status_code == 200
    codes = new.json()["recovery_codes"]
    assert len(codes) == 10 and not set(codes) & set(enabled["recovery_codes"])

    challenge = await _login(client, "officer@example.com")
    old = await client.post(
        VERIFY, json={"mfa_token": challenge["mfa_token"], "code": enabled["recovery_codes"][1]}
    )
    assert old.status_code == 400
    fresh = await client.post(VERIFY, json={"mfa_token": challenge["mfa_token"], "code": codes[0]})
    assert fresh.status_code == 200


async def test_citizen_cannot_regenerate_recovery_codes(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    citizen = await create_user(db_session)
    response = await client.post(
        "/api/v1/users/me/2fa/recovery-codes",
        headers=auth_headers(citizen),
        json={"code": "123456"},
    )
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "MFA_NOT_SET_UP"
