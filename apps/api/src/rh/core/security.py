"""Security primitives: password hashing and JWT creation/validation.

This module deliberately knows nothing about users, roles or HTTP. The auth
module builds login/refresh endpoints and the ``get_current_user`` dependency
on top of these functions.

Token claims: ``sub`` (subject, e.g. the user id as a string), ``type``
(``"access"`` | ``"refresh"``), ``iat``, ``exp``, ``jti`` (unique id - use it
for refresh-token rotation / revocation) plus any ``extra_claims`` on access
tokens (e.g. ``{"roles": ["citizen"]}``).
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from enum import StrEnum
from typing import Any

import jwt
from pwdlib import PasswordHash

from rh.core.config import Settings, get_settings
from rh.core.errors import UnauthorizedError

_password_hash = PasswordHash.recommended()  # Argon2id

RESERVED_CLAIMS = frozenset({"sub", "type", "iat", "exp", "jti", "nbf", "iss", "aud"})


class TokenType(StrEnum):
    ACCESS = "access"
    REFRESH = "refresh"
    #: Short-lived proof that the password step of a staff login succeeded; exchanged
    #: for real tokens at the two-step-login endpoints (rh.modules.auth.mfa).
    MFA_CHALLENGE = "mfa_challenge"


# ----------------------------------------------------------------------------- passwords


def hash_password(password: str) -> str:
    """Hash a plaintext password with Argon2id."""
    return _password_hash.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """Return ``True`` if ``password`` matches ``password_hash``. Never raises."""
    try:
        return _password_hash.verify(password, password_hash)
    except Exception:
        return False


# ----------------------------------------------------------------------------- tokens


def _encode(
    subject: str,
    token_type: TokenType,
    expires_delta: timedelta,
    extra_claims: dict[str, Any] | None,
    settings: Settings,
) -> str:
    now = datetime.now(UTC)
    claims: dict[str, Any] = dict(extra_claims or {})
    claims.update(
        {
            "sub": str(subject),
            "type": token_type.value,
            "iss": settings.jwt_issuer,
            "aud": settings.token_audience,
            "iat": now,
            "exp": now + expires_delta,
            "jti": uuid.uuid4().hex,
        }
    )
    return jwt.encode(claims, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def create_access_token(
    subject: str | uuid.UUID,
    extra_claims: dict[str, Any] | None = None,
    *,
    expires_delta: timedelta | None = None,
    settings: Settings | None = None,
) -> str:
    """Create a short-lived access token (``ACCESS_TOKEN_EXPIRE_MINUTES``)."""
    settings = settings or get_settings()
    if extra_claims and (clash := RESERVED_CLAIMS & extra_claims.keys()):
        raise ValueError(f"extra_claims may not override reserved claims: {sorted(clash)}")
    delta = expires_delta or timedelta(minutes=settings.access_token_expire_minutes)
    return _encode(str(subject), TokenType.ACCESS, delta, extra_claims, settings)


def create_refresh_token(
    subject: str | uuid.UUID,
    extra_claims: dict[str, Any] | None = None,
    *,
    expires_delta: timedelta | None = None,
    settings: Settings | None = None,
) -> str:
    """Create a long-lived refresh token (``REFRESH_TOKEN_EXPIRE_DAYS``)."""
    settings = settings or get_settings()
    if extra_claims and (clash := RESERVED_CLAIMS & extra_claims.keys()):
        raise ValueError(f"extra_claims may not override reserved claims: {sorted(clash)}")
    delta = expires_delta or timedelta(days=settings.refresh_token_expire_days)
    return _encode(str(subject), TokenType.REFRESH, delta, extra_claims, settings)


def create_mfa_challenge_token(
    subject: str | uuid.UUID,
    extra_claims: dict[str, Any],
    *,
    expires_delta: timedelta,
    settings: Settings | None = None,
) -> str:
    """Create a short-lived two-step-login challenge token (see ``TokenType``)."""
    settings = settings or get_settings()
    if clash := RESERVED_CLAIMS & extra_claims.keys():
        raise ValueError(f"extra_claims may not override reserved claims: {sorted(clash)}")
    return _encode(str(subject), TokenType.MFA_CHALLENGE, expires_delta, extra_claims, settings)


def decode_token(
    token: str,
    expected_type: TokenType | str,
    *,
    settings: Settings | None = None,
) -> dict[str, Any]:
    """Validate ``token`` and return its claims.

    Raises :class:`UnauthorizedError` with code ``TOKEN_EXPIRED`` for an expired
    token and ``INVALID_TOKEN`` for anything else (bad signature, malformed,
    missing claims, wrong ``type``, ``iss`` or ``aud`` - e.g. a token from another
    environment).
    """
    settings = settings or get_settings()
    try:
        claims: dict[str, Any] = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
            issuer=settings.jwt_issuer,
            audience=settings.token_audience,
            options={"require": ["sub", "type", "iss", "aud", "iat", "exp", "jti"]},
        )
    except jwt.ExpiredSignatureError as exc:
        raise UnauthorizedError("Token has expired.", code="TOKEN_EXPIRED") from exc
    except jwt.InvalidTokenError as exc:
        raise UnauthorizedError("Invalid token.", code="INVALID_TOKEN") from exc

    if claims.get("type") != TokenType(expected_type).value:
        raise UnauthorizedError("Invalid token type.", code="INVALID_TOKEN")
    return claims
