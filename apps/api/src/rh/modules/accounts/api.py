"""Account email routes (audit F-09, F-10, decision 7).

Shared (``/auth``, used by the web and usable by the mobile app):

* ``POST /auth/email-verification/request`` / ``/confirm``
* ``POST /auth/password/forgot`` / ``/reset``
* ``POST /auth/invitations/check`` / ``/accept``

Administrator, camelCase (``/web/staff-invitations``): create, resend, revoke.

Request routes always answer ``202 {"status": "accepted"}``; every failed code is
``400 INVALID_CODE``. Limits: per client IP and per address for requests, per client IP
for code submissions, and wrong codes per address across codes.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Request, status

from rh.core.config import Settings, get_settings
from rh.core.db import SessionDep
from rh.core.ratelimit import RateLimiterDep, client_ip, enforce
from rh.core.schemas import ErrorResponse
from rh.modules.accounts import service
from rh.modules.accounts.email import EmailSenderDep
from rh.modules.accounts.models import AccountCode
from rh.modules.accounts.schemas import (
    Accepted,
    CodeConfirm,
    Done,
    EmailRequest,
    InvitationAccept,
    InvitationCreate,
    InvitationOut,
    PasswordResetRequest,
)
from rh.modules.auth.dependencies import require_permissions
from rh.modules.auth.schemas import MfaChallengeResponse
from rh.modules.users.models import User
from rh.modules.users.rbac import PermissionCode, RoleCode

router = APIRouter(prefix="/auth", tags=["auth"])
web_router = APIRouter(prefix="/web/staff-invitations", tags=["web"])

SettingsDep = Annotated[Settings, Depends(get_settings)]
AdminUser = Annotated[User, Depends(require_permissions(PermissionCode.USERS_MANAGE))]


def _err(description: str) -> dict[str, object]:
    return {"model": ErrorResponse, "description": description}


REQUEST_ERRORS: dict[int | str, dict[str, object]] = {
    429: _err("`RATE_LIMITED` (per IP or per address), see `Retry-After`."),
    503: _err("`EMAIL_UNAVAILABLE` or `RATE_LIMITER_UNAVAILABLE`."),
}
CODE_ERRORS: dict[int | str, dict[str, object]] = {
    400: _err("`INVALID_CODE`: wrong, used, replaced or expired (never says which)."),
    429: _err("`RATE_LIMITED` (per IP, or too many wrong codes for this address)."),
}


async def _limit_request(
    limiter: RateLimiterDep, settings: Settings, request: Request, scope: str, email: str
) -> None:
    await enforce(
        limiter, f"{scope}:ip", client_ip(request), settings.rate_limit_account_request_ip
    )
    await enforce(limiter, f"{scope}:email", email, settings.rate_limit_account_request_email)


async def _limit_confirm(limiter: RateLimiterDep, settings: Settings, request: Request) -> None:
    await enforce(
        limiter, "account_confirm:ip", client_ip(request), settings.rate_limit_account_confirm_ip
    )


# ----------------------------------------------------------------------------- verification


@router.post(
    "/email-verification/request",
    response_model=Accepted,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Email a verification code",
    responses=REQUEST_ERRORS,
)
async def request_verification(
    body: EmailRequest,
    request: Request,
    session: SessionDep,
    limiter: RateLimiterDep,
    settings: SettingsDep,
    sender: EmailSenderDep,
) -> Accepted:
    """Sends a 6-digit code if the address belongs to an active account that is not
    verified yet. The answer is the same either way. A new request replaces the old code."""
    await _limit_request(limiter, settings, request, "verify_email", body.email)
    await service.request_email_verification(session, settings, sender, body.email)
    return Accepted()


@router.post(
    "/email-verification/confirm",
    response_model=Done,
    summary="Confirm the email address with the code",
    responses=CODE_ERRORS,
)
async def confirm_verification(
    body: CodeConfirm,
    request: Request,
    session: SessionDep,
    limiter: RateLimiterDep,
    settings: SettingsDep,
) -> Done:
    await _limit_confirm(limiter, settings, request)
    await service.confirm_email_verification(
        session, limiter, settings, email=body.email, code=body.code, request=request
    )
    return Done(status="verified")


# ----------------------------------------------------------------------------- password reset


@router.post(
    "/password/forgot",
    response_model=Accepted,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Email a password reset code",
    responses=REQUEST_ERRORS,
)
async def forgot_password(
    body: EmailRequest,
    request: Request,
    session: SessionDep,
    limiter: RateLimiterDep,
    settings: SettingsDep,
    sender: EmailSenderDep,
) -> Accepted:
    """Citizens and staff. Same answer whether or not the address has an account."""
    await _limit_request(limiter, settings, request, "reset_password", body.email)
    await service.request_password_reset(session, settings, sender, body.email)
    return Accepted()


@router.post(
    "/password/reset",
    response_model=Done,
    summary="Set a new password with the reset code",
    responses={
        **CODE_ERRORS,
        422: _err("`VALIDATION_ERROR` (password rules) or `PASSWORD_BREACHED`."),
    },
)
async def reset_password(
    body: PasswordResetRequest,
    request: Request,
    session: SessionDep,
    limiter: RateLimiterDep,
    settings: SettingsDep,
) -> Done:
    """Same password rules as sign-up (length, not only digits, not breached). Signs the
    account out on every device. Staff still need their two-step code at sign-in."""
    await _limit_confirm(limiter, settings, request)
    await service.reset_password(
        session,
        limiter,
        settings,
        email=body.email,
        code=body.code,
        password=body.password,
        request=request,
    )
    return Done(status="password_reset")


# ----------------------------------------------------------------------------- invitations


@router.post(
    "/invitations/check",
    response_model=Done,
    summary="Check a staff invitation code",
    responses=CODE_ERRORS,
)
async def check_invitation(
    body: CodeConfirm,
    request: Request,
    session: SessionDep,
    limiter: RateLimiterDep,
    settings: SettingsDep,
) -> Done:
    """Does not use the code. Wrong codes count towards the limits."""
    await _limit_confirm(limiter, settings, request)
    await service.check_invitation(session, limiter, settings, email=body.email, code=body.code)
    return Done(status="valid")


@router.post(
    "/invitations/accept",
    response_model=MfaChallengeResponse,
    summary="Accept a staff invitation",
    responses={
        **CODE_ERRORS,
        409: _err("`EMAIL_TAKEN`."),
        422: _err("`VALIDATION_ERROR` (password rules) or `PASSWORD_BREACHED`."),
    },
)
async def accept_invitation(
    body: InvitationAccept,
    request: Request,
    session: SessionDep,
    limiter: RateLimiterDep,
    settings: SettingsDep,
) -> MfaChallengeResponse:
    """Creates the staff account and its agency membership, then answers exactly like a
    staff password login: `mfa_stage: "enroll"`. No token until two-step login is set up
    (`/auth/2fa/setup` + `/auth/2fa/enable`)."""
    await _limit_confirm(limiter, settings, request)
    challenge = await service.accept_invitation(
        session,
        limiter,
        settings,
        email=body.email,
        code=body.code,
        password=body.password,
        full_name=body.full_name,
        request=request,
    )
    return MfaChallengeResponse(
        mfa_token=challenge.token, mfa_stage=challenge.stage.value, expires_in=challenge.expires_in
    )


def invitation_out(row: AccountCode) -> InvitationOut:
    if row.consumed_at is not None:
        state = "accepted"
    elif row.revoked_at is not None:
        state = "revoked"
    elif row.expires_at <= datetime.now(UTC):
        state = "expired"
    else:
        state = "pending"
    assert row.role is not None and row.agency_id is not None  # noqa: S101 - invitation rows
    return InvitationOut(
        id=row.id,
        email=row.email,
        role=row.role,
        agency_id=row.agency_id,
        team_id=row.team_id,
        expires_at=row.expires_at,
        status=state,  # type: ignore[arg-type]
    )


ADMIN_ERRORS: dict[int | str, dict[str, object]] = {
    401: _err("`NOT_AUTHENTICATED`, `INVALID_TOKEN`, `TOKEN_EXPIRED` or `MFA_REQUIRED`."),
    403: _err("`INSUFFICIENT_PERMISSIONS` (needs `users:manage`)."),
    503: _err("`EMAIL_UNAVAILABLE`."),
}


@web_router.post(
    "",
    response_model=InvitationOut,
    status_code=status.HTTP_201_CREATED,
    summary="Invite a staff member (web)",
    responses={
        **ADMIN_ERRORS,
        409: _err("`EMAIL_TAKEN`."),
        422: _err("`VALIDATION_ERROR` (role, agency or team)."),
    },
)
async def create_invitation(
    body: InvitationCreate,
    request: Request,
    actor: AdminUser,
    session: SessionDep,
    settings: SettingsDep,
    sender: EmailSenderDep,
) -> InvitationOut:
    """Administrators only. Emails a 6-digit invitation code. Roles: `authority_officer`
    or `supervisor`. The invited person sets a password and must enrol two-step login."""
    row = await service.create_invitation(
        session,
        settings,
        sender,
        actor=actor,
        email=body.email,
        role=RoleCode(body.role),
        agency_id=body.agency_id,
        team_id=body.team_id,
        full_name=body.full_name,
        request=request,
    )
    return invitation_out(row)


@web_router.post(
    "/{invitation_id}/resend",
    response_model=InvitationOut,
    summary="Send a new invitation code (web)",
    responses={
        **ADMIN_ERRORS,
        404: _err("`INVITATION_NOT_FOUND`."),
        409: _err("`INVITATION_CLOSED`."),
    },
)
async def resend_invitation(
    invitation_id: uuid.UUID,
    request: Request,
    actor: AdminUser,
    session: SessionDep,
    settings: SettingsDep,
    sender: EmailSenderDep,
) -> InvitationOut:
    """The old code stops working; the answer is the new invitation (new `id`)."""
    row = await service.resend_invitation(
        session, settings, sender, actor=actor, invitation_id=invitation_id, request=request
    )
    return invitation_out(row)


@web_router.post(
    "/{invitation_id}/revoke",
    response_model=InvitationOut,
    summary="Cancel an invitation (web)",
    responses={
        **ADMIN_ERRORS,
        404: _err("`INVITATION_NOT_FOUND`."),
        409: _err("`INVITATION_CLOSED`."),
    },
)
async def revoke_invitation(
    invitation_id: uuid.UUID, request: Request, actor: AdminUser, session: SessionDep
) -> InvitationOut:
    row = await service.revoke_invitation(
        session, actor=actor, invitation_id=invitation_id, request=request
    )
    return invitation_out(row)
