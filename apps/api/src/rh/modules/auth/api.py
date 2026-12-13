"""Authentication endpoints (``/api/v1/auth``). Full reference: ``docs/api/AUTH.md``.

* ``POST /auth/register``    - citizen sign-up with email + password -> tokens (201).
* ``POST /auth/login``       - email/phone + password -> tokens.
* ``POST /auth/refresh``     - rotate a refresh token -> new tokens.
* ``POST /auth/logout``      - revoke a refresh token (204, idempotent).
* ``POST /auth/otp/request`` - send a 6-digit SMS code (202).
* ``POST /auth/otp/verify``  - check the code -> tokens (creates the citizen if new).

Error codes: ``EMAIL_TAKEN``/``PHONE_TAKEN`` (409), ``INVALID_CREDENTIALS``,
``INVALID_TOKEN``, ``TOKEN_EXPIRED``, ``TOKEN_REUSED`` (401), ``ACCOUNT_DISABLED``,
``OTP_LOGIN_NOT_ALLOWED`` (403),
``OTP_EXPIRED``/``OTP_INVALID`` (400), ``OTP_RATE_LIMITED``/``OTP_ATTEMPTS_EXCEEDED``
(429), ``RATE_LIMITED`` (429, per-IP / per-account limits, ``Retry-After``),
``SMS_UNAVAILABLE`` (503), ``VALIDATION_ERROR`` (422).
"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Request, status

from rh.core.config import Settings, get_settings
from rh.core.db import SessionDep
from rh.core.errors import UnauthorizedError
from rh.core.ratelimit import RateLimiterDep, client_ip, enforce, record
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

SettingsDep = Annotated[Settings, Depends(get_settings)]
_RATE_LIMITED = {"model": ErrorResponse, "description": "`RATE_LIMITED` - see `Retry-After`."}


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
    responses={409: _err("`EMAIL_TAKEN` or `PHONE_TAKEN`."), 429: _RATE_LIMITED},
)
async def register(
    body: RegisterRequest,
    session: SessionDep,
    request: Request,
    limiter: RateLimiterDep,
    settings: SettingsDep,
) -> AuthResponse:
    """Creates a `citizen` account and signs it in. Password: 10-128 characters, not
    only digits."""
    await enforce(limiter, "register:ip", client_ip(request), settings.rate_limit_register_ip)
    result = await service.register(session, body, request)
    return await _auth_response(session, result)


@router.post(
    "/login",
    response_model=AuthResponse,
    summary="Sign in with email/phone and password",
    responses={
        401: _err("`INVALID_CREDENTIALS` (unknown account or wrong password)."),
        403: _err("`ACCOUNT_DISABLED`."),
        429: _RATE_LIMITED,
    },
)
async def login(
    body: LoginRequest,
    session: SessionDep,
    request: Request,
    limiter: RateLimiterDep,
    settings: SettingsDep,
) -> AuthResponse:
    """`identifier` is an email address or an E.164 phone number (`+233...`).

    Rate limited per client IP, and per account after repeated wrong passwords
    (429 `RATE_LIMITED`, also for the right password until the window passes)."""
    await enforce(limiter, "login:ip", client_ip(request), settings.rate_limit_login_ip)
    account = service.identifier_key(body.identifier)
    await enforce(
        limiter, "login:account", account, settings.rate_limit_login_account, consume=False
    )
    try:
        result = await service.login(session, body.identifier, body.password, request)
    except UnauthorizedError:
        await record(limiter, "login:account", account, settings.rate_limit_login_account)
        raise
    return await _auth_response(session, result)


@router.post(
    "/refresh",
    response_model=AuthResponse,
    summary="Exchange a refresh token for a new token pair",
    responses={
        401: _err("`INVALID_TOKEN`, `TOKEN_EXPIRED` or `TOKEN_REUSED` - sign in again."),
        403: _err("`ACCOUNT_DISABLED`."),
        429: _RATE_LIMITED,
    },
)
async def refresh(
    body: RefreshRequest,
    session: SessionDep,
    request: Request,
    limiter: RateLimiterDep,
    settings: SettingsDep,
) -> AuthResponse:
    """Refresh tokens are single use: store the new `refresh_token` from the response.
    Presenting a used token again signs the user out everywhere (`TOKEN_REUSED`)."""
    await enforce(limiter, "refresh:ip", client_ip(request), settings.rate_limit_refresh_ip)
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
        429: _err("`OTP_RATE_LIMITED` (per phone) or `RATE_LIMITED` (per IP) - see `Retry-After`."),
        503: _err("`SMS_UNAVAILABLE`."),
    },
)
async def request_otp(
    body: OtpRequest,
    session: SessionDep,
    sender: SmsSenderDep,
    request: Request,
    limiter: RateLimiterDep,
    settings: SettingsDep,
) -> OtpRequestResponse:
    """Works for new and existing phone numbers alike (no account enumeration).
    Limits: one code per phone per `OTP_RESEND_SECONDS`, `OTP_MAX_SENDS_PER_WINDOW` per
    phone per window, and `RATE_LIMIT_OTP_REQUEST_IP` per client IP."""
    await enforce(limiter, "otp_request:ip", client_ip(request), settings.rate_limit_otp_request_ip)
    expires_in = await service.request_otp(session, body.phone, sender)
    return OtpRequestResponse(expires_in=expires_in, resend_after=settings.otp_resend_seconds)


@router.post(
    "/otp/verify",
    response_model=OtpVerifyResponse,
    summary="Sign in (or sign up) with an SMS code",
    responses={
        400: _err("`OTP_EXPIRED` or `OTP_INVALID` (details: attempts left)."),
        403: _err(
            "`ACCOUNT_DISABLED`, or `OTP_LOGIN_NOT_ALLOWED` (staff accounts sign in with "
            "email + password)."
        ),
        429: _err(
            "`OTP_ATTEMPTS_EXCEEDED` (too many wrong codes for this phone) or "
            "`RATE_LIMITED` (per IP)."
        ),
    },
)
async def verify_otp(
    body: OtpVerifyRequest,
    session: SessionDep,
    request: Request,
    limiter: RateLimiterDep,
    settings: SettingsDep,
) -> OtpVerifyResponse:
    """Creates a verified `citizen` account if the phone number is new
    (`is_new_user: true`). Only citizen accounts can sign in by SMS; a number another
    account merely claimed at registration (unverified) moves to its verified owner."""
    await enforce(limiter, "otp_verify:ip", client_ip(request), settings.rate_limit_otp_verify_ip)
    result = await service.verify_otp(session, body.phone, body.code, request)
    base = await _auth_response(session, result)
    return OtpVerifyResponse(**base.model_dump(), is_new_user=result.is_new_user)
