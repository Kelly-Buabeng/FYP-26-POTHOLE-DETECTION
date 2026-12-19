"""Two-step login (TOTP) for staff accounts - PLAN.md §9, review item D-01.

Who: every account with a role other than ``citizen`` (``User.requires_mfa``). Citizens
sign in with a password or an SMS code and never see this.

Flow::

    POST /auth/login {identifier, password}
      -> citizen: tokens (unchanged)
      -> staff:   {"mfa_required": true, "mfa_token": "...", "mfa_stage": "enroll"|"verify"}

    stage "enroll" (first staff login, or after an administrator reset):
      POST /auth/2fa/setup  {mfa_token}        -> {secret, otpauth_uri}  (QR code)
      POST /auth/2fa/enable {mfa_token, code}  -> tokens + 10 recovery codes (shown once)
    stage "verify":
      POST /auth/2fa/verify {mfa_token, code}  -> tokens  (code = TOTP or a recovery code)

Sessions opened this way carry ``mfa: true`` in their access and refresh tokens;
``get_current_user`` rejects staff tokens without it (401 ``MFA_REQUIRED``).

Security properties:

* the challenge token (``TokenType.MFA_CHALLENGE``) lives ``MFA_CHALLENGE_TTL_SECONDS``
  (5 min), is bound to the account's ``token_version`` (a password change or
  deactivation kills it) and to its stage;
* TOTP secrets are encrypted with AES-256-GCM (``rh.core.keys``), bound to the user id;
* an accepted TOTP step is stored and never accepted again (replay), under a row lock so
  two concurrent requests cannot both use one code;
* recovery codes are 50-bit random, stored as HMAC-SHA256, single use;
* failed codes are rate limited per account and per IP by the routes, and audited.
"""

from __future__ import annotations

import hashlib
import hmac
import secrets
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from enum import StrEnum

from fastapi import Request
from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from rh.core.config import get_settings
from rh.core.errors import AppError, ConflictError, ForbiddenError, UnauthorizedError
from rh.core.keys import DecryptionError, KeyPurpose, decrypt, derive_key, encrypt
from rh.core.security import TokenType, create_mfa_challenge_token, decode_token
from rh.modules.audit.service import record_audit
from rh.modules.auth import totp
from rh.modules.auth.models import MfaRecoveryCode
from rh.modules.auth.tokens import (
    TokenPair,
    invalidate_access_tokens,
    issue_token_pair,
    revoke_all_refresh_tokens,
)
from rh.modules.users.models import Role, User

RECOVERY_CODE_COUNT = 10
_RECOVERY_ALPHABET = "abcdefghjkmnpqrstuvwxyz23456789"  # no 0/o, 1/l/i
_RECOVERY_GROUP = 5


class MfaStage(StrEnum):
    ENROLL = "enroll"
    VERIFY = "verify"


@dataclass(frozen=True)
class MfaChallenge:
    token: str
    stage: MfaStage
    expires_in: int


@dataclass(frozen=True)
class MfaLogin:
    user: User
    tokens: TokenPair
    recovery_codes: list[str] | None = None


# ----------------------------------------------------------------------------- errors


def _challenge_invalid() -> UnauthorizedError:
    return UnauthorizedError(
        "The sign-in step has expired or is invalid. Sign in again.",
        code="MFA_CHALLENGE_INVALID",
    )


def _code_invalid() -> AppError:
    # 400, not 401: a wrong code must not trigger the client's token-refresh logic.
    return AppError(
        "The verification code is incorrect.",
        code="MFA_CODE_INVALID",
        details=[{"field": "body.code", "message": "Incorrect code.", "type": "mfa_code"}],
    )


# ----------------------------------------------------------------------------- challenge


def issue_challenge(user: User) -> MfaChallenge:
    """The challenge returned by a correct staff password (no tokens yet)."""
    ttl = get_settings().mfa_challenge_ttl_seconds
    stage = MfaStage.VERIFY if user.mfa_enabled else MfaStage.ENROLL
    token = create_mfa_challenge_token(
        user.id,
        {"stage": stage.value, "ver": user.token_version or 0},
        expires_delta=timedelta(seconds=ttl),
    )
    return MfaChallenge(token=token, stage=stage, expires_in=ttl)


def challenge_subject(token: str) -> str | None:
    """The user id in a valid challenge token (for rate-limit keys), else ``None``."""
    try:
        return str(decode_token(token, TokenType.MFA_CHALLENGE)["sub"])
    except (UnauthorizedError, KeyError):
        return None


async def _lock_user(session: AsyncSession, user_id: uuid.UUID) -> User | None:
    return await session.scalar(
        select(User)
        .where(User.id == user_id)
        .options(selectinload(User.roles).selectinload(Role.permissions))
        .with_for_update(of=User)
        .execution_options(populate_existing=True)
    )


async def user_from_challenge(session: AsyncSession, token: str, stage: MfaStage) -> User:
    """Validate a challenge token for ``stage``; returns the user, row-locked.

    401 ``MFA_CHALLENGE_INVALID`` for a bad/expired token, the wrong stage, a password
    change or deactivation since it was issued, or an account that no longer needs 2FA.
    """
    try:
        claims = decode_token(token, TokenType.MFA_CHALLENGE)
        user_id = uuid.UUID(str(claims["sub"]))
    except (UnauthorizedError, ValueError) as exc:
        raise _challenge_invalid() from exc
    if claims.get("stage") != stage.value:
        raise _challenge_invalid()
    user = await _lock_user(session, user_id)
    if (
        user is None
        or not user.is_active
        or claims.get("ver", 0) != user.token_version
        or not user.requires_mfa
    ):
        raise _challenge_invalid()
    if stage is MfaStage.ENROLL and user.mfa_enabled:
        raise ConflictError("Two-step login is already set up.", code="MFA_ALREADY_ENABLED")
    if stage is MfaStage.VERIFY and not user.mfa_enabled:
        raise _challenge_invalid()
    return user


# ----------------------------------------------------------------------------- secrets


def _encrypt_secret(user: User, secret_b32: str) -> str:
    return encrypt(
        secret_b32.encode(),
        purpose=KeyPurpose.TOTP_SECRET_ENCRYPTION,
        associated_data=user.id.bytes,
    )


def _decrypt_secret(user: User) -> str:
    if not user.totp_secret_encrypted:
        raise ConflictError("Two-step login is not set up yet.", code="MFA_NOT_SET_UP")
    try:
        return decrypt(
            user.totp_secret_encrypted,
            purpose=KeyPurpose.TOTP_SECRET_ENCRYPTION,
            associated_data=user.id.bytes,
        ).decode()
    except DecryptionError as exc:  # key rotated or row tampered with
        raise ConflictError(
            "Two-step login must be set up again; ask an administrator to reset it.",
            code="MFA_RESET_REQUIRED",
        ) from exc


def _check_totp(user: User, code: str) -> bool:
    step = totp.verify(_decrypt_secret(user), code, last_step=user.totp_last_step)
    if step is None:
        return False
    user.totp_last_step = step
    return True


# ----------------------------------------------------------------------------- recovery codes


def normalize_recovery_code(code: str) -> str:
    return "".join(ch for ch in code.lower() if ch.isalnum())


def _hash_recovery_code(code: str) -> str:
    key = derive_key(KeyPurpose.RECOVERY_CODE_HMAC)
    return hmac.new(key, normalize_recovery_code(code).encode(), hashlib.sha256).hexdigest()


def _new_recovery_code() -> str:
    chars = "".join(secrets.choice(_RECOVERY_ALPHABET) for _ in range(2 * _RECOVERY_GROUP))
    return f"{chars[:_RECOVERY_GROUP]}-{chars[_RECOVERY_GROUP:]}"


async def _replace_recovery_codes(session: AsyncSession, user: User) -> list[str]:
    await session.execute(delete(MfaRecoveryCode).where(MfaRecoveryCode.user_id == user.id))
    codes = [_new_recovery_code() for _ in range(RECOVERY_CODE_COUNT)]
    session.add_all(
        MfaRecoveryCode(user_id=user.id, code_hash=_hash_recovery_code(code)) for code in codes
    )
    await session.flush()
    return codes


async def _use_recovery_code(session: AsyncSession, user: User, code: str) -> bool:
    row = await session.scalar(
        select(MfaRecoveryCode)
        .where(
            MfaRecoveryCode.user_id == user.id,
            MfaRecoveryCode.code_hash == _hash_recovery_code(code),
            MfaRecoveryCode.used_at.is_(None),
        )
        .with_for_update()
    )
    if row is None:
        return False
    row.used_at = datetime.now(UTC)
    return True


async def remaining_recovery_codes(session: AsyncSession, user: User) -> int:
    return int(
        await session.scalar(
            select(func.count())
            .select_from(MfaRecoveryCode)
            .where(MfaRecoveryCode.user_id == user.id, MfaRecoveryCode.used_at.is_(None))
        )
        or 0
    )


# ----------------------------------------------------------------------------- use cases


async def begin_enrolment(
    session: AsyncSession, user: User, request: Request | None = None
) -> tuple[str, str]:
    """Create (or replace) a pending secret; returns ``(secret, otpauth_uri)``. Commits."""
    secret = totp.generate_secret()
    user.totp_secret_encrypted = _encrypt_secret(user, secret)
    user.totp_last_step = None
    await record_audit(
        session,
        action="auth.mfa_enrollment_started",
        entity_type="user",
        entity_id=user.id,
        actor_user_id=user.id,
        request=request,
    )
    await session.commit()
    account = user.email or user.phone or str(user.id)
    return secret, totp.provisioning_uri(secret, account)


async def _complete(
    session: AsyncSession, user: User, request: Request | None, *, method: str
) -> TokenPair:
    user.last_login_at = datetime.now(UTC)
    tokens = await issue_token_pair(session, user, request, mfa=True)
    await record_audit(
        session,
        action="auth.login",
        entity_type="user",
        entity_id=user.id,
        actor_user_id=user.id,
        details={"method": method},
        request=request,
    )
    return tokens


async def _record_failure(session: AsyncSession, user: User, request: Request | None) -> None:
    await record_audit(
        session,
        action="auth.mfa_failed",
        entity_type="user",
        entity_id=user.id,
        actor_user_id=user.id,
        request=request,
    )
    await session.commit()


async def enable(
    session: AsyncSession, user: User, code: str, request: Request | None = None
) -> MfaLogin:
    """Confirm enrolment with a first TOTP code; returns tokens + recovery codes."""
    if not _check_totp(user, code):
        await _record_failure(session, user, request)
        raise _code_invalid()
    user.mfa_enabled_at = datetime.now(UTC)
    codes = await _replace_recovery_codes(session, user)
    await record_audit(
        session,
        action="auth.mfa_enabled",
        entity_type="user",
        entity_id=user.id,
        actor_user_id=user.id,
        request=request,
    )
    tokens = await _complete(session, user, request, method="password+totp")
    await session.commit()
    return MfaLogin(user=user, tokens=tokens, recovery_codes=codes)


async def verify(
    session: AsyncSession, user: User, code: str, request: Request | None = None
) -> MfaLogin:
    """Second step of a staff login: a TOTP code or an unused recovery code."""
    if code.isdigit() and len(code) == totp.DIGITS:
        ok, method = _check_totp(user, code), "password+totp"
    else:
        ok, method = await _use_recovery_code(session, user, code), "password+recovery_code"
    if not ok:
        await _record_failure(session, user, request)
        raise _code_invalid()
    tokens = await _complete(session, user, request, method=method)
    await session.commit()
    return MfaLogin(user=user, tokens=tokens)


async def regenerate_recovery_codes(
    session: AsyncSession, user: User, code: str, request: Request | None = None
) -> list[str]:
    """New recovery codes (the old ones stop working); needs a current TOTP code."""
    locked = await _lock_user(session, user.id)
    if locked is None or not locked.mfa_enabled:
        raise ConflictError("Two-step login is not set up.", code="MFA_NOT_SET_UP")
    if not _check_totp(locked, code):
        await _record_failure(session, locked, request)
        raise _code_invalid()
    codes = await _replace_recovery_codes(session, locked)
    await record_audit(
        session,
        action="user.mfa_recovery_codes_regenerated",
        entity_type="user",
        entity_id=locked.id,
        actor_user_id=locked.id,
        request=request,
    )
    await session.commit()
    return codes


async def reset(
    session: AsyncSession, actor: User, user: User, request: Request | None = None
) -> None:
    """Administrator reset (lost phone): clear the secret and recovery codes and sign the
    user out everywhere; they enrol again at their next login. Commits."""
    if user.id == actor.id:
        raise ForbiddenError(
            "Another administrator must reset your two-step login.",
            code="CANNOT_RESET_OWN_MFA",
        )
    user.totp_secret_encrypted = None
    user.mfa_enabled_at = None
    user.totp_last_step = None
    await session.execute(delete(MfaRecoveryCode).where(MfaRecoveryCode.user_id == user.id))
    invalidate_access_tokens(user)
    revoked = await revoke_all_refresh_tokens(session, user.id)
    await record_audit(
        session,
        action="user.mfa_reset",
        entity_type="user",
        entity_id=user.id,
        actor_user_id=actor.id,
        details={"revoked_refresh_tokens": revoked},
        request=request,
    )
    await session.commit()
