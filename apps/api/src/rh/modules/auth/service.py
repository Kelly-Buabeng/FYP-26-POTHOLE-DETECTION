"""Authentication use cases: register, password login, refresh rotation, logout, SMS OTP.

Every function owns its transaction (commits) and writes audit rows in it. Failed
attempts that must leave a trace (failed login, wrong OTP, token reuse) commit the
audit row / attempt counter *before* raising.

Abuse limits: per-IP / per-account request limits are enforced by the routes
(``rh.core.ratelimit``); the per-phone OTP limits below are stored in the database
(``otp_codes``), so they hold across processes and restarts.

Staff accounts complete the password login with two-step login (TOTP,
``rh.modules.auth.mfa``); SMS sign-in is refused for them.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from fastapi import Request
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from rh.core.config import get_settings
from rh.core.errors import (
    AppError,
    ForbiddenError,
    NotFoundError,
    TooManyRequestsError,
    UnauthorizedError,
)
from rh.core.security import TokenType, decode_token, verify_password
from rh.modules.audit.service import record_audit
from rh.modules.auth import mfa
from rh.modules.auth import otp as otp_codes
from rh.modules.auth.breached import ensure_not_breached
from rh.modules.auth.models import OtpCode, OtpPurpose
from rh.modules.auth.schemas import RegisterRequest
from rh.modules.auth.sms import SmsSender, mask_phone
from rh.modules.auth.tokens import (
    TokenPair,
    get_refresh_token_for_update,
    issue_token_pair,
    refresh_token_id,
    revoke_all_refresh_tokens,
)
from rh.modules.auth.validators import dummy_verify, normalize_email, normalize_phone
from rh.modules.users import service as users_service
from rh.modules.users.models import User
from rh.modules.users.rbac import RoleCode

logger = logging.getLogger(__name__)

_MAX_AUDIT_IDENTIFIER = 320


@dataclass(frozen=True)
class AuthResult:
    user: User
    tokens: TokenPair
    is_new_user: bool = False


def identifier_key(identifier: str) -> str:
    """Canonical form of a login identifier, used as the per-account rate-limit key."""
    identifier = identifier.strip()
    try:
        return normalize_phone(identifier) if identifier.startswith("+") else identifier.lower()
    except ValueError:
        return identifier.lower()


def mask_identifier(identifier: str) -> str:
    """Mask a login identifier for audit rows (PII minimisation; users sometimes type a
    password into the identifier field). ``kwame@example.com`` -> ``k***@example.com``,
    ``+233241234567`` -> ``+233******567``, anything else -> ``***``."""
    identifier = identifier.strip()
    if identifier.startswith("+"):
        try:
            return mask_phone(normalize_phone(identifier))
        except ValueError:
            return "***"
    try:
        local, domain = normalize_email(identifier).split("@", 1)
    except ValueError:
        return "***"
    return f"{local[0]}***@{domain[:_MAX_AUDIT_IDENTIFIER]}"


def _invalid_credentials() -> UnauthorizedError:
    return UnauthorizedError("Invalid credentials.", code="INVALID_CREDENTIALS")


def _account_disabled() -> ForbiddenError:
    return ForbiddenError("This account has been disabled.", code="ACCOUNT_DISABLED")


async def _complete_login(
    session: AsyncSession,
    user: User,
    request: Request | None,
    *,
    action: str,
    method: str,
) -> TokenPair:
    user.last_login_at = datetime.now(UTC)
    tokens = await issue_token_pair(session, user, request)
    await record_audit(
        session,
        action=action,
        entity_type="user",
        entity_id=user.id,
        actor_user_id=user.id,
        details={"method": method},
        request=request,
    )
    await session.commit()
    return tokens


# ----------------------------------------------------------------------------- password


async def register(
    session: AsyncSession, data: RegisterRequest, request: Request | None = None
) -> AuthResult:
    """Self-registration with email + password; always the ``citizen`` role.

    409 ``EMAIL_TAKEN`` / ``PHONE_TAKEN``; 422 ``PASSWORD_BREACHED``. The email/phone are
    not verified yet.
    """
    await ensure_not_breached(data.password, field="body.password")
    user = await users_service.create_citizen(
        session,
        email=data.email,
        phone=data.phone,
        full_name=data.full_name,
        password=data.password,
    )
    tokens = await _complete_login(
        session, user, request, action="auth.register", method="password"
    )
    return AuthResult(user=user, tokens=tokens, is_new_user=True)


async def _find_by_identifier(session: AsyncSession, identifier: str) -> User | None:
    if identifier.startswith("+"):
        try:
            return await users_service.get_user_by_phone(session, normalize_phone(identifier))
        except ValueError:
            return None
    try:
        return await users_service.get_user_by_email(session, normalize_email(identifier))
    except ValueError:
        return None


async def login(
    session: AsyncSession, identifier: str, password: str, request: Request | None = None
) -> AuthResult | mfa.MfaChallenge:
    """Email/phone + password login.

    401 ``INVALID_CREDENTIALS`` for an unknown identifier, an account without a
    password (OTP-only) or a wrong password - indistinguishable, with a dummy hash
    verification so timing is similar. 403 ``ACCOUNT_DISABLED`` only after the
    password was verified (so disabled accounts cannot be probed without it).

    Staff accounts get an :class:`~rh.modules.auth.mfa.MfaChallenge` instead of tokens
    (two-step login, ``rh.modules.auth.mfa``).
    """
    identifier = identifier.strip()
    user = await _find_by_identifier(session, identifier)
    if user is None or not user.password_hash:
        dummy_verify(password)
        ok, reason = False, "unknown_user" if user is None else "no_password"
    else:
        ok = verify_password(password, user.password_hash)
        reason = "wrong_password"

    if ok and user is not None and not user.is_active:
        ok, reason = False, "account_disabled"

    if not ok:
        await record_audit(
            session,
            action="auth.login_failed",
            entity_type="user",
            entity_id=user.id if user else None,
            details={"identifier": mask_identifier(identifier), "reason": reason},
            request=request,
        )
        await session.commit()
        if reason == "account_disabled":
            raise _account_disabled()
        raise _invalid_credentials()

    assert user is not None  # noqa: S101 - narrowed above
    if user.requires_mfa:
        # Staff: the password is only the first step (PLAN.md §9). No tokens yet; the
        # client completes the login at /auth/2fa/* with the challenge token.
        challenge = mfa.issue_challenge(user)
        await record_audit(
            session,
            action="auth.mfa_challenge",
            entity_type="user",
            entity_id=user.id,
            actor_user_id=user.id,
            details={"stage": challenge.stage.value},
            request=request,
        )
        await session.commit()
        return challenge
    tokens = await _complete_login(session, user, request, action="auth.login", method="password")
    return AuthResult(user=user, tokens=tokens)


# ----------------------------------------------------------------------------- refresh tokens


async def refresh(
    session: AsyncSession, refresh_token: str, request: Request | None = None
) -> AuthResult:
    """Rotate a refresh token: revoke it and issue a new pair.

    401 ``INVALID_TOKEN`` / ``TOKEN_EXPIRED`` for a bad token; 401 ``TOKEN_REUSED``
    when the token was already rotated or revoked - every active refresh token of
    the user is then revoked (the token was probably stolen); 403 ``ACCOUNT_DISABLED``.
    """
    claims = decode_token(refresh_token, TokenType.REFRESH)
    token_id = refresh_token_id(claims)
    row = await get_refresh_token_for_update(session, token_id)
    if row is None or str(row.user_id) != str(claims["sub"]):
        raise UnauthorizedError("Invalid token.", code="INVALID_TOKEN")

    if row.revoked_at is not None:
        revoked = await revoke_all_refresh_tokens(session, row.user_id)
        await record_audit(
            session,
            action="auth.token_reuse_detected",
            entity_type="user",
            entity_id=row.user_id,
            details={"refresh_token_id": str(token_id), "revoked_refresh_tokens": revoked},
            request=request,
        )
        await session.commit()
        logger.warning("refresh token reuse detected", extra={"user_id": str(row.user_id)})
        raise UnauthorizedError(
            "This refresh token has already been used. Please sign in again.",
            code="TOKEN_REUSED",
        )

    now = datetime.now(UTC)
    if row.expires_at <= now:
        raise UnauthorizedError("Token has expired.", code="TOKEN_EXPIRED")

    try:
        user = await users_service.get_user(session, row.user_id)
    except NotFoundError as exc:  # pragma: no cover - rows cascade with the user
        raise UnauthorizedError("Invalid token.", code="INVALID_TOKEN") from exc
    if not user.is_active:
        raise _account_disabled()

    tokens = await issue_token_pair(session, user, request, mfa=claims.get("mfa") is True)
    row.revoked_at = now
    row.replaced_by_id = tokens.refresh_token_id
    await session.commit()
    return AuthResult(user=user, tokens=tokens)


async def logout(session: AsyncSession, refresh_token: str) -> None:
    """Revoke ``refresh_token``. Idempotent: an expired, already revoked or unknown
    (but correctly signed) token is a no-op. 401 ``INVALID_TOKEN`` for a forged one."""
    try:
        claims = decode_token(refresh_token, TokenType.REFRESH)
    except UnauthorizedError as exc:
        if exc.code == "TOKEN_EXPIRED":
            return
        raise
    row = await get_refresh_token_for_update(session, refresh_token_id(claims))
    if row is not None and row.revoked_at is None and str(row.user_id) == str(claims["sub"]):
        row.revoked_at = datetime.now(UTC)
        await session.commit()


# ----------------------------------------------------------------------------- SMS OTP


async def _db_now(session: AsyncSession) -> datetime:
    """Database ``now()`` - the same clock as the ``created_at`` server defaults."""
    value = await session.scalar(select(func.now()))
    assert value is not None  # noqa: S101
    return value


async def request_otp(session: AsyncSession, phone: str, sender: SmsSender) -> int:
    """Send a new 6-digit login code to ``phone``; returns its lifetime in seconds.

    429 ``OTP_RATE_LIMITED`` (with ``Retry-After``) when a code was sent to this phone
    less than ``OTP_RESEND_SECONDS`` ago, or ``OTP_MAX_SENDS_PER_WINDOW`` codes were
    sent in the last ``OTP_WINDOW_SECONDS`` (SMS cost abuse). Earlier unused codes are
    invalidated. The response does not reveal whether the phone already has an account.
    """
    settings = get_settings()
    now = await _db_now(session)
    purpose = OtpPurpose.LOGIN
    window_start = now - timedelta(seconds=settings.otp_window_seconds)

    sent_in_window, oldest_in_window = (
        await session.execute(
            select(func.count(OtpCode.id), func.min(OtpCode.created_at)).where(
                OtpCode.phone == phone,
                OtpCode.purpose == purpose,
                OtpCode.created_at > window_start,
            )
        )
    ).one()
    if sent_in_window >= settings.otp_max_sends_per_window and oldest_in_window is not None:
        wait = (oldest_in_window - window_start).total_seconds()
        raise TooManyRequestsError(
            "Too many codes were requested for this number. Please try again later.",
            code="OTP_RATE_LIMITED",
            retry_after=max(int(wait) + 1, 1),
        )

    last_sent = await session.scalar(
        select(func.max(OtpCode.created_at)).where(
            OtpCode.phone == phone, OtpCode.purpose == purpose
        )
    )
    if last_sent is not None:
        wait = settings.otp_resend_seconds - (now - last_sent).total_seconds()
        if wait > 0:
            raise TooManyRequestsError(
                "A code was sent recently. Please wait before requesting another.",
                code="OTP_RATE_LIMITED",
                retry_after=int(wait) + (0 if wait.is_integer() else 1),
            )

    await session.execute(
        update(OtpCode)
        .where(
            OtpCode.phone == phone,
            OtpCode.purpose == purpose,
            OtpCode.consumed_at.is_(None),
            OtpCode.expires_at > now,
        )
        .values(expires_at=now)
        .execution_options(synchronize_session=False)
    )
    code = otp_codes.generate_code()
    session.add(
        OtpCode(
            phone=phone,
            purpose=purpose,
            code_hash=otp_codes.hash_code(phone, purpose.value, code),
            expires_at=now + timedelta(seconds=settings.otp_ttl_seconds),
        )
    )
    await session.flush()
    minutes = max(settings.otp_ttl_seconds // 60, 1)
    await sender.send(
        phone,
        f"Your RoadWatch code is {code}. It expires in {minutes} minutes. Never share this code.",
    )
    await session.commit()
    logger.info("otp sent", extra={"phone": mask_phone(phone)})
    return settings.otp_ttl_seconds


async def verify_otp(
    session: AsyncSession, phone: str, code: str, request: Request | None = None
) -> AuthResult:
    """Check a login code; sign in, creating the citizen account if the phone is new.

    Only citizen accounts may sign in this way (403 ``OTP_LOGIN_NOT_ALLOWED`` for staff).
    A phone number that another account merely claimed at registration (unverified) is
    released from that account; the verified owner gets their own account.

    400 ``OTP_EXPIRED`` (no valid code: expired, used or never requested),
    400 ``OTP_INVALID`` (wrong code; ``details`` has the attempts left),
    429 ``OTP_ATTEMPTS_EXCEEDED`` (``OTP_MAX_ATTEMPTS`` wrong codes - request a new one -
    or ``OTP_MAX_FAILED_PER_WINDOW`` wrong codes for this phone across all its codes in
    the last ``OTP_WINDOW_SECONDS``, so requesting new codes does not reset the budget),
    403 ``ACCOUNT_DISABLED``.
    """
    settings = get_settings()
    now = await _db_now(session)
    purpose = OtpPurpose.LOGIN
    window_start = now - timedelta(seconds=settings.otp_window_seconds)

    failed_in_window = await session.scalar(
        select(func.coalesce(func.sum(OtpCode.attempts), 0)).where(
            OtpCode.phone == phone,
            OtpCode.purpose == purpose,
            OtpCode.created_at > window_start,
        )
    )
    if int(failed_in_window or 0) >= settings.otp_max_failed_per_window:
        raise _attempts_exceeded()
    otp = await session.scalar(
        select(OtpCode)
        .where(
            OtpCode.phone == phone,
            OtpCode.purpose == purpose,
            OtpCode.consumed_at.is_(None),
            OtpCode.expires_at > now,
        )
        .order_by(OtpCode.created_at.desc())
        .limit(1)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    if otp is None:
        raise AppError("The code has expired or was not requested.", code="OTP_EXPIRED")
    if otp.attempts >= settings.otp_max_attempts:
        raise _attempts_exceeded()

    if not otp_codes.verify_code(phone, purpose.value, code, otp.code_hash):
        otp.attempts += 1
        remaining = min(
            settings.otp_max_attempts - otp.attempts,
            settings.otp_max_failed_per_window - int(failed_in_window or 0) - 1,
        )
        await session.commit()
        if remaining <= 0:
            raise _attempts_exceeded()
        raise AppError(
            "The code is incorrect.",
            code="OTP_INVALID",
            details=[
                {
                    "field": "body.code",
                    "message": f"{remaining} attempt(s) left.",
                    "type": "attempts_remaining",
                }
            ],
        )

    otp.consumed_at = now
    user = await users_service.get_user_by_phone(session, phone)
    if user is not None and not user.role_codes <= {RoleCode.CITIZEN}:
        # Staff sign in with email + password (+ 2FA later), never with an SMS code
        # alone: SIM swaps and shared phones must not open a privileged account
        # (RW-SEC-17). The code is used up either way.
        await session.commit()
        raise ForbiddenError(
            "Staff accounts sign in with email and password.", code="OTP_LOGIN_NOT_ALLOWED"
        )
    if user is not None and user.phone_verified_at is None and user.email is not None:
        # The number was only *claimed* at registration (never verified); whoever just
        # received the SMS proves they own it, so the claim is released and the owner
        # gets their own account instead of the claimant's (RW-SEC-16).
        await users_service.release_unverified_phone(session, user, request)
        user = None
    is_new = user is None
    if user is None:
        user = await users_service.create_citizen(session, phone=phone, phone_verified=True)
    else:
        if not user.is_active:
            await session.commit()  # the code is used up either way
            raise _account_disabled()
        if user.phone_verified_at is None:
            user.phone_verified_at = datetime.now(UTC)
            user.is_verified = True

    tokens = await _complete_login(
        session,
        user,
        request,
        action="auth.register" if is_new else "auth.login",
        method="otp",
    )
    return AuthResult(user=user, tokens=tokens, is_new_user=is_new)


def _attempts_exceeded() -> TooManyRequestsError:
    return TooManyRequestsError(
        "Too many incorrect attempts. Request a new code.", code="OTP_ATTEMPTS_EXCEEDED"
    )
