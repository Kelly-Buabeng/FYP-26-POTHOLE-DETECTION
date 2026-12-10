"""Authentication endpoints (``/api/v1/auth``). Full reference: ``docs/api/AUTH.md``.

* ``POST /auth/register``    - citizen sign-up with email + password -> tokens (201).
* ``POST /auth/login``       - email/phone + password -> tokens.
* ``POST /auth/refresh``     - rotate a refresh token -> new tokens.
* ``POST /auth/logout``      - revoke a refresh token (204, idempotent).
* ``POST /auth/otp/request`` - send a 6-digit SMS code (202).
* ``POST /auth/otp/verify``  - check the code -> tokens (creates the citizen if new).

Error codes: ``EMAIL_TAKEN``/``PHONE_TAKEN`` (409), ``INVALID_CREDENTIALS``,
``INVALID_TOKEN``, ``TOKEN_EXPIRED``, ``TOKEN_REUSED`` (401), ``ACCOUNT_DISABLED`` (403),
``OTP_EXPIRED``/``OTP_INVALID`` (400), ``OTP_RATE_LIMITED``/``OTP_ATTEMPTS_EXCEEDED``
(429), ``SMS_UNAVAILABLE`` (503), ``VALIDATION_ERROR`` (422).
"""

from __future__ import annotations

from fastapi import APIRouter, Request, status

from rh.core.config import get_settings
from rh.core.db import SessionDep
from rh.core.schemas import ErrorResponse
from rh.modules.auth import service
from rh.modules.auth.schemas import (
    AuthResponse,
    LoginRequest,
    LogoutRequest,
    OtpRequest,
    OtpRequestResponse,
    OtpVerifyRequest,
    OtpVerifyResponse,
    RefreshRequest,
    RegisterRequest,
)
from rh.modules.auth.sms import SmsSenderDep
from rh.modules.users import service as users_service

router = APIRouter(prefix="/auth", tags=["auth"])


def _err(description: str) -> dict[str, object]:
    return {"model": ErrorResponse, "description": description}


async def _auth_response(session: SessionDep, result: service.AuthResult) -> AuthResponse:
    return AuthResponse(
        access_token=result.tokens.access_token,
        refresh_token=result.tokens.refresh_token,
        expires_in=result.tokens.expires_in,
        refresh_expires_in=result.tokens.refresh_expires_in,
        user=await users_service.to_user_out(session, result.user),
    )


@router.post(
    "/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a citizen account (email + password)",
    responses={409: _err("`EMAIL_TAKEN` or `PHONE_TAKEN`.")},
)
async def register(body: RegisterRequest, session: SessionDep, request: Request) -> AuthResponse:
    """Creates a `citizen` account and signs it in. Password: 10-128 characters, not
    only digits."""
    result = await service.register(session, body, request)
    return await _auth_response(session, result)


@router.post(
    "/login",
    response_model=AuthResponse,
    summary="Sign in with email/phone and password",
    responses={
        401: _err("`INVALID_CREDENTIALS` (unknown account or wrong password)."),
        403: _err("`ACCOUNT_DISABLED`."),
    },
)
async def login(body: LoginRequest, session: SessionDep, request: Request) -> AuthResponse:
    """`identifier` is an email address or an E.164 phone number (`+233...`)."""
    result = await service.login(session, body.identifier, body.password, request)
    return await _auth_response(session, result)


@router.post(
    "/refresh",
    response_model=AuthResponse,
    summary="Exchange a refresh token for a new token pair",
    responses={
        401: _err("`INVALID_TOKEN`, `TOKEN_EXPIRED` or `TOKEN_REUSED` - sign in again."),
        403: _err("`ACCOUNT_DISABLED`."),
    },
)
async def refresh(body: RefreshRequest, session: SessionDep, request: Request) -> AuthResponse:
    """Refresh tokens are single use: store the new `refresh_token` from the response.
    Presenting a used token again signs the user out everywhere (`TOKEN_REUSED`)."""
    result = await service.refresh(session, body.refresh_token, request)
    return await _auth_response(session, result)


@router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Revoke a refresh token",
    responses={401: _err("`INVALID_TOKEN` (forged/malformed token).")},
)
async def logout(body: LogoutRequest, session: SessionDep) -> None:
    """Idempotent. The access token stays valid until it expires; discard it client-side."""
    await service.logout(session, body.refresh_token)


@router.post(
    "/otp/request",
    response_model=OtpRequestResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Send a one-time sign-in code by SMS",
    responses={
        429: _err("`OTP_RATE_LIMITED` - see the `Retry-After` header."),
        503: _err("`SMS_UNAVAILABLE`."),
    },
)
async def request_otp(
    body: OtpRequest, session: SessionDep, sender: SmsSenderDep
) -> OtpRequestResponse:
    """Works for new and existing phone numbers alike (no account enumeration)."""
    expires_in = await service.request_otp(session, body.phone, sender)
    return OtpRequestResponse(expires_in=expires_in, resend_after=get_settings().otp_resend_seconds)


@router.post(
    "/otp/verify",
    response_model=OtpVerifyResponse,
    summary="Sign in (or sign up) with an SMS code",
    responses={
        400: _err("`OTP_EXPIRED` or `OTP_INVALID` (details: attempts left)."),
        403: _err("`ACCOUNT_DISABLED`."),
        429: _err("`OTP_ATTEMPTS_EXCEEDED` - request a new code."),
    },
)
async def verify_otp(
    body: OtpVerifyRequest, session: SessionDep, request: Request
) -> OtpVerifyResponse:
    """Creates a verified `citizen` account if the phone number is new
    (`is_new_user: true`)."""
    result = await service.verify_otp(session, body.phone, body.code, request)
    base = await _auth_response(session, result)
    return OtpVerifyResponse(**base.model_dump(), is_new_user=result.is_new_user)
