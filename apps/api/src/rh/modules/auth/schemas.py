"""Auth request/response schemas. Tokens are returned to the client only once, in
:class:`AuthResponse`; the server never stores them (only the refresh token's ``jti``)."""

from __future__ import annotations

from typing import Literal

from pydantic import Field, field_validator

from rh.core.schemas import APIModel, RequestModel
from rh.modules.auth.otp import OTP_LENGTH
from rh.modules.auth.validators import (
    Password,
    check_password_policy,
    normalize_email,
    normalize_phone,
)
from rh.modules.users.schemas import UserOut

# ----------------------------------------------------------------------------- requests


class RegisterRequest(RequestModel):
    """Citizen self-registration. The role is always `citizen` (never client-chosen)."""

    email: str = Field(min_length=3, max_length=320, examples=["ama@example.com"])
    password: Password = Field(
        description="10-128 characters, not only digits.", examples=["correct horse battery"]
    )
    full_name: str | None = Field(
        default=None,
        min_length=1,
        max_length=200,
        examples=["Ama Mensah"],
        description="Optional (the web sign-up form asks only for email and password).",
    )
    phone: str | None = Field(
        default=None,
        max_length=32,
        description="Optional, E.164 (`+233241234567`). Not verified by registration.",
    )

    @field_validator("email")
    @classmethod
    def _email(cls, value: str) -> str:
        return normalize_email(value)

    @field_validator("phone")
    @classmethod
    def _phone(cls, value: str | None) -> str | None:
        return normalize_phone(value) if value else None

    @field_validator("password")
    @classmethod
    def _policy(cls, value: str) -> str:
        return check_password_policy(value)


class LoginRequest(RequestModel):
    identifier: str = Field(
        min_length=3,
        max_length=320,
        description="Email address or E.164 phone number.",
        examples=["ama@example.com"],
    )
    password: Password


class RefreshRequest(RequestModel):
    refresh_token: str = Field(min_length=1, max_length=4096)


class LogoutRequest(RequestModel):
    refresh_token: str = Field(min_length=1, max_length=4096)


class OtpRequest(RequestModel):
    phone: str = Field(max_length=32, examples=["+233241234567"])

    @field_validator("phone")
    @classmethod
    def _phone(cls, value: str) -> str:
        return normalize_phone(value)


class OtpVerifyRequest(OtpRequest):
    code: str = Field(
        min_length=OTP_LENGTH, max_length=OTP_LENGTH, pattern=r"^[0-9]+$", examples=["123456"]
    )


# ----------------------------------------------------------------------------- responses


class AuthResponse(APIModel):
    access_token: str
    refresh_token: str
    token_type: Literal["bearer"] = "bearer"  # noqa: S105 - OAuth2 token type, not a secret
    expires_in: int = Field(description="Access-token lifetime in seconds.")
    refresh_expires_in: int = Field(description="Refresh-token lifetime in seconds.")
    user: UserOut


class OtpVerifyResponse(AuthResponse):
    is_new_user: bool = Field(description="True when this verification created the account.")


class MfaTokenRequest(RequestModel):
    mfa_token: str = Field(min_length=1, max_length=4096, description="From `/auth/login`.")


class MfaCodeRequest(MfaTokenRequest):
    code: str = Field(
        min_length=6,
        max_length=32,
        description="6-digit authenticator code, or (verify only) a recovery code.",
        examples=["123456"],
    )


class MfaEnableRequest(MfaTokenRequest):
    code: str = Field(min_length=6, max_length=6, pattern=r"^[0-9]+$", examples=["123456"])


# ----------------------------------------------------------------------------- 2FA responses


class MfaChallengeResponse(APIModel):
    """Returned by ``/auth/login`` for staff accounts instead of tokens."""

    mfa_required: Literal[True] = True
    mfa_token: str = Field(description="Short-lived; send to `/auth/2fa/*`.")
    mfa_stage: Literal["enroll", "verify"] = Field(
        description="`enroll`: set up an authenticator app first. `verify`: enter a code."
    )
    expires_in: int = Field(description="Seconds until `mfa_token` expires.")


class MfaSetupResponse(APIModel):
    secret: str = Field(description="Base32 TOTP secret, for manual entry.")
    otpauth_uri: str = Field(description="Show as a QR code for the authenticator app.")


class MfaEnableResponse(AuthResponse):
    recovery_codes: list[str] = Field(
        description="10 single-use codes for a lost phone. Shown once; store them safely."
    )


class OtpRequestResponse(APIModel):
    expires_in: int = Field(description="Seconds until the code expires.")
    resend_after: int = Field(description="Seconds before another code may be requested.")
