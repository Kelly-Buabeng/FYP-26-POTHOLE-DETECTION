"""Email verification, password reset and staff invitations (audit F-09, F-10, decision 7).

Rules shared by all three:

* Codes are 6 digits (the web's form), random (``secrets``), stored only as an HMAC,
  single use, expiring, and dead after ``ACCOUNT_CODE_MAX_ATTEMPTS`` wrong tries.
  Requesting a new code revokes the previous one, and wrong codes are also counted per
  address across codes (``RATE_LIMIT_ACCOUNT_FAILURES_EMAIL``), so asking for a new
  code does not reset the guessing budget.
* Request endpoints answer the same way whether or not an account exists, and every
  failed confirmation is the same ``400 INVALID_CODE``: nothing reveals whether an
  address is registered.
* A password set by reset or invitation goes through the same length policy and
  breached-password check (D-07) as sign-up. A reset signs the account out everywhere.
* Invitations only create ``authority_officer`` or ``supervisor`` accounts, and the new
  account still has to enrol two-step login before it gets any token (F-11 unchanged).
"""

from __future__ import annotations

import hashlib
import hmac
import secrets
import uuid
from datetime import UTC, datetime, timedelta

from fastapi import Request
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from rh.core.config import Settings
from rh.core.errors import AppError, ConflictError, NotFoundError, ValidationAppError
from rh.core.keys import KeyPurpose, derive_key
from rh.core.ratelimit import RateLimiter, enforce, record
from rh.core.security import hash_password
from rh.modules.accounts.email import EmailMessage, EmailSender, mask_email
from rh.modules.accounts.models import AccountCode, CodePurpose
from rh.modules.agencies.models import Agency, AgencyMembership, MembershipPosition, Team
from rh.modules.audit.service import record_audit
from rh.modules.auth import mfa
from rh.modules.auth.breached import ensure_not_breached
from rh.modules.auth.tokens import invalidate_access_tokens, revoke_all_refresh_tokens
from rh.modules.users import service as users_service
from rh.modules.users.models import User
from rh.modules.users.rbac import RoleCode

CODE_LENGTH = 6
#: Roles an invitation may grant. Administrators are created by administrators only.
INVITABLE_ROLES = (RoleCode.AUTHORITY_OFFICER, RoleCode.SUPERVISOR)
POSITION_FOR_ROLE = {
    RoleCode.AUTHORITY_OFFICER: MembershipPosition.OFFICER,
    RoleCode.SUPERVISOR: MembershipPosition.SUPERVISOR,
}


class InvalidCodeError(AppError):
    status_code = 400
    code = "INVALID_CODE"
    message = "The code is invalid or has expired."


# ----------------------------------------------------------------------------- codes


def generate_code() -> str:
    return f"{secrets.randbelow(10**CODE_LENGTH):0{CODE_LENGTH}d}"


def hash_code(email: str, purpose: CodePurpose, code: str) -> str:
    key = derive_key(KeyPurpose.ACCOUNT_CODE_HMAC)
    message = f"account-code:v1:{purpose.value}:{email}:{code}".encode()
    return hmac.new(key, message, hashlib.sha256).hexdigest()


def _now() -> datetime:
    return datetime.now(UTC)


def _ttl(settings: Settings, purpose: CodePurpose) -> int:
    return {
        CodePurpose.VERIFY_EMAIL: settings.email_verification_ttl_seconds,
        CodePurpose.RESET_PASSWORD: settings.password_reset_ttl_seconds,
        CodePurpose.STAFF_INVITE: settings.staff_invitation_ttl_seconds,
    }[purpose]


async def _revoke_open(session: AsyncSession, email: str, purpose: CodePurpose) -> None:
    await session.execute(
        update(AccountCode)
        .where(
            AccountCode.email == email,
            AccountCode.purpose == purpose.value,
            AccountCode.consumed_at.is_(None),
            AccountCode.revoked_at.is_(None),
        )
        .values(revoked_at=_now())
        .execution_options(synchronize_session=False)
    )


async def _new_code(
    session: AsyncSession,
    settings: Settings,
    *,
    email: str,
    purpose: CodePurpose,
    user_id: uuid.UUID | None,
    **invitation: object,
) -> tuple[AccountCode, str]:
    await _revoke_open(session, email, purpose)
    plain = generate_code()
    row = AccountCode(
        purpose=purpose.value,
        email=email,
        user_id=user_id,
        code_hash=hash_code(email, purpose, plain),
        expires_at=_now() + timedelta(seconds=_ttl(settings, purpose)),
        **invitation,
    )
    session.add(row)
    await session.flush()
    return row, plain


async def _check_code(
    session: AsyncSession,
    limiter: RateLimiter,
    settings: Settings,
    *,
    email: str,
    purpose: CodePurpose,
    code: str,
) -> AccountCode:
    """The live code row for ``email`` if ``code`` matches; else 400 ``INVALID_CODE``.

    Wrong codes count against the row (``attempts``) and against the address across
    codes (429 ``RATE_LIMITED`` once over the budget). Does not consume or commit on
    success; commits the counters on failure.
    """
    failures = f"{purpose.value}:{email}"
    await enforce(
        limiter,
        "account_code_failures",
        failures,
        settings.rate_limit_account_failures_email,
        consume=False,
    )
    row = await session.scalar(
        select(AccountCode)
        .where(
            AccountCode.email == email,
            AccountCode.purpose == purpose.value,
            AccountCode.consumed_at.is_(None),
            AccountCode.revoked_at.is_(None),
        )
        .order_by(AccountCode.created_at.desc())
        .limit(1)
        .with_for_update()
    )
    expected = hash_code(email, purpose, code)
    if (
        row is None
        or row.expires_at <= _now()
        or row.attempts >= settings.account_code_max_attempts
        or not hmac.compare_digest(row.code_hash, expected)
    ):
        if row is not None and row.expires_at > _now():
            row.attempts += 1
        await session.commit()
        await record(
            limiter, "account_code_failures", failures, settings.rate_limit_account_failures_email
        )
        raise InvalidCodeError()
    return row


async def _send(sender: EmailSender, to: str, subject: str, body: str) -> None:
    await sender.send(EmailMessage(to=to, subject=subject, body=body))


async def _active_user(session: AsyncSession, email: str) -> User | None:
    user = await users_service.get_user_by_email(session, email)
    return user if user is not None and user.is_active else None


# ----------------------------------------------------------------------------- verification


async def request_email_verification(
    session: AsyncSession, settings: Settings, sender: EmailSender, email: str
) -> None:
    """Send a verification code if ``email`` is an active, unverified account. Silent
    otherwise (same answer either way)."""
    user = await _active_user(session, email)
    if user is None or user.email_verified_at is not None:
        return
    _row, plain = await _new_code(
        session, settings, email=email, purpose=CodePurpose.VERIFY_EMAIL, user_id=user.id
    )
    minutes = settings.email_verification_ttl_seconds // 60
    await _send(
        sender,
        email,
        "Your RoadWatch verification code",
        f"Your verification code is {plain}. It expires in {minutes} minutes.",
    )
    await session.commit()


async def confirm_email_verification(
    session: AsyncSession,
    limiter: RateLimiter,
    settings: Settings,
    *,
    email: str,
    code: str,
    request: Request | None,
) -> None:
    row = await _check_code(
        session, limiter, settings, email=email, purpose=CodePurpose.VERIFY_EMAIL, code=code
    )
    user = await session.get(User, row.user_id) if row.user_id else None
    if user is None or not user.is_active or user.email != email:
        raise InvalidCodeError()
    row.consumed_at = _now()
    user.email_verified_at = user.email_verified_at or _now()
    user.is_verified = True
    await record_audit(
        session,
        action="auth.email_verified",
        entity_type="user",
        entity_id=user.id,
        actor_user_id=user.id,
        request=request,
    )
    await session.commit()


# ----------------------------------------------------------------------------- password reset


async def request_password_reset(
    session: AsyncSession, settings: Settings, sender: EmailSender, email: str
) -> None:
    """Send a reset code if ``email`` is an active account (citizen or staff). Silent
    otherwise."""
    user = await _active_user(session, email)
    if user is None:
        return
    _row, plain = await _new_code(
        session, settings, email=email, purpose=CodePurpose.RESET_PASSWORD, user_id=user.id
    )
    minutes = settings.password_reset_ttl_seconds // 60
    await _send(
        sender,
        email,
        "Reset your RoadWatch password",
        f"Your password reset code is {plain}. It expires in {minutes} minutes. "
        "If you did not ask for this, ignore this email.",
    )
    await session.commit()


async def reset_password(
    session: AsyncSession,
    limiter: RateLimiter,
    settings: Settings,
    *,
    email: str,
    code: str,
    password: str,
    request: Request | None,
) -> None:
    """Set a new password with a reset code. The password already passed the length
    policy (request model); the breached check runs after the code is accepted so a
    wrong code reveals nothing, and a refused password leaves the code usable."""
    row = await _check_code(
        session, limiter, settings, email=email, purpose=CodePurpose.RESET_PASSWORD, code=code
    )
    user = await session.get(User, row.user_id) if row.user_id else None
    if user is None or not user.is_active or user.email != email:
        raise InvalidCodeError()
    await ensure_not_breached(password, field="body.password", settings=settings)
    row.consumed_at = _now()
    user.password_hash = hash_password(password)
    # Proving control of the address also verifies it.
    user.email_verified_at = user.email_verified_at or _now()
    invalidate_access_tokens(user)
    revoked = await revoke_all_refresh_tokens(session, user.id)
    await record_audit(
        session,
        action="auth.password_reset",
        entity_type="user",
        entity_id=user.id,
        actor_user_id=user.id,
        details={"refresh_tokens_revoked": revoked},
        request=request,
    )
    await session.commit()


# ----------------------------------------------------------------------------- invitations


def _invalid(field: str, message: str) -> ValidationAppError:
    return ValidationAppError("Invalid invitation.", details=[{"field": field, "message": message}])


async def create_invitation(
    session: AsyncSession,
    settings: Settings,
    sender: EmailSender,
    *,
    actor: User,
    email: str,
    role: RoleCode,
    agency_id: uuid.UUID,
    team_id: uuid.UUID | None,
    full_name: str | None,
    request: Request | None,
) -> AccountCode:
    if role not in INVITABLE_ROLES:
        raise _invalid("body.role", "Only authority_officer or supervisor can be invited.")
    if await users_service.get_user_by_email(session, email) is not None:
        raise ConflictError("An account with this email already exists.", code="EMAIL_TAKEN")
    agency = await session.get(Agency, agency_id)
    if agency is None or not agency.is_active:
        raise _invalid("body.agencyId", "Unknown or inactive agency.")
    if team_id is not None:
        team = await session.get(Team, team_id)
        if team is None or team.agency_id != agency_id or not team.is_active:
            raise _invalid("body.teamId", "Team does not belong to the agency.")
    row, plain = await _new_code(
        session,
        settings,
        email=email,
        purpose=CodePurpose.STAFF_INVITE,
        user_id=None,
        created_by_id=actor.id,
        role=role.value,
        agency_id=agency_id,
        team_id=team_id,
        full_name=full_name,
    )
    await _send_invitation(sender, settings, email, agency.name, plain)
    await record_audit(
        session,
        action="auth.invitation_created",
        entity_type="account_code",
        entity_id=row.id,
        actor_user_id=actor.id,
        details={"email": mask_email(email), "role": role.value, "agency_id": str(agency_id)},
        request=request,
    )
    await session.commit()
    return row


async def _send_invitation(
    sender: EmailSender, settings: Settings, email: str, agency: str, plain: str
) -> None:
    hours = settings.staff_invitation_ttl_seconds // 3600
    await _send(
        sender,
        email,
        "You are invited to RoadWatch",
        f"You have been invited to join {agency} on RoadWatch. Your invitation code is "
        f"{plain}. It expires in {hours} hours. You will set up two-step login when you "
        "first sign in.",
    )


async def _pending_invitation(session: AsyncSession, invitation_id: uuid.UUID) -> AccountCode:
    row = await session.scalar(
        select(AccountCode)
        .where(
            AccountCode.id == invitation_id,
            AccountCode.purpose == CodePurpose.STAFF_INVITE.value,
        )
        .with_for_update()
    )
    if row is None:
        raise NotFoundError("Invitation not found.", code="INVITATION_NOT_FOUND")
    if row.consumed_at is not None or row.revoked_at is not None:
        raise ConflictError("The invitation is no longer pending.", code="INVITATION_CLOSED")
    return row


async def resend_invitation(
    session: AsyncSession,
    settings: Settings,
    sender: EmailSender,
    *,
    actor: User,
    invitation_id: uuid.UUID,
    request: Request | None,
) -> AccountCode:
    """Replace a pending invitation's code (the old code stops working)."""
    old = await _pending_invitation(session, invitation_id)
    agency = await session.get(Agency, old.agency_id) if old.agency_id else None
    if agency is None:
        raise ConflictError("The invitation is no longer pending.", code="INVITATION_CLOSED")
    row, plain = await _new_code(
        session,
        settings,
        email=old.email,
        purpose=CodePurpose.STAFF_INVITE,
        user_id=None,
        created_by_id=actor.id,
        role=old.role,
        agency_id=old.agency_id,
        team_id=old.team_id,
        full_name=old.full_name,
    )
    await _send_invitation(sender, settings, old.email, agency.name, plain)
    await record_audit(
        session,
        action="auth.invitation_resent",
        entity_type="account_code",
        entity_id=row.id,
        actor_user_id=actor.id,
        details={"replaces": str(old.id)},
        request=request,
    )
    await session.commit()
    return row


async def revoke_invitation(
    session: AsyncSession, *, actor: User, invitation_id: uuid.UUID, request: Request | None
) -> AccountCode:
    row = await _pending_invitation(session, invitation_id)
    row.revoked_at = _now()
    await record_audit(
        session,
        action="auth.invitation_revoked",
        entity_type="account_code",
        entity_id=row.id,
        actor_user_id=actor.id,
        request=request,
    )
    await session.commit()
    return row


async def check_invitation(
    session: AsyncSession, limiter: RateLimiter, settings: Settings, *, email: str, code: str
) -> None:
    """Validate an invitation code without using it (the web's first invitation step)."""
    await _check_code(
        session, limiter, settings, email=email, purpose=CodePurpose.STAFF_INVITE, code=code
    )


async def accept_invitation(
    session: AsyncSession,
    limiter: RateLimiter,
    settings: Settings,
    *,
    email: str,
    code: str,
    password: str,
    full_name: str | None,
    request: Request | None,
) -> mfa.MfaChallenge:
    """Create the staff account from an invitation. No tokens: the answer is the same
    two-step-login challenge as a staff password login (``mfa_stage: "enroll"``)."""
    row = await _check_code(
        session, limiter, settings, email=email, purpose=CodePurpose.STAFF_INVITE, code=code
    )
    agency = await session.get(Agency, row.agency_id) if row.agency_id else None
    if agency is None or not agency.is_active or row.role is None:
        raise InvalidCodeError()
    if await users_service.get_user_by_email(session, email) is not None:
        raise ConflictError("An account with this email already exists.", code="EMAIL_TAKEN")
    await ensure_not_breached(password, field="body.password", settings=settings)
    role = RoleCode(row.role)
    user = User(
        email=email,
        full_name=full_name or row.full_name,
        password_hash=hash_password(password),
        is_active=True,
        is_verified=True,
        email_verified_at=_now(),
        roles=await users_service.get_roles_by_codes(session, [role.value]),
    )
    # _insert_user turns a concurrent sign-up with the same email into 409 EMAIL_TAKEN.
    await users_service._insert_user(session, user)
    team_id = row.team_id
    if team_id is not None:
        team = await session.get(Team, team_id)
        if team is None or team.agency_id != agency.id or not team.is_active:
            team_id = None
    session.add(
        AgencyMembership(
            user_id=user.id,
            agency_id=agency.id,
            team_id=team_id,
            position=POSITION_FOR_ROLE[role],
        )
    )
    row.consumed_at = _now()
    row.user_id = user.id
    await record_audit(
        session,
        action="auth.invitation_accepted",
        entity_type="user",
        entity_id=user.id,
        actor_user_id=user.id,
        details={"invitation": str(row.id), "role": role.value, "agency_id": str(agency.id)},
        request=request,
    )
    await session.commit()
    return mfa.issue_challenge(user)
