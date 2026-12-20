"""Time-based one-time passwords (RFC 6238 TOTP over RFC 4226 HOTP) for staff 2FA.

Parameters are the authenticator-app defaults (Google Authenticator, Microsoft
Authenticator, Authy, 1Password ...): HMAC-SHA1, 6 digits, 30-second steps. Verification
accepts the current step and one step either side (clock drift), and only a step *newer*
than the last accepted one, so a code can never be replayed (RFC 6238 §5.2).

Secrets are 160 random bits (RFC 4226 §4 recommends at least 128) and are stored
encrypted (``rh.core.keys``), never in plain text.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import secrets
import struct
import time
from urllib.parse import quote, urlencode

DIGITS = 6
PERIOD_SECONDS = 30
#: Steps accepted either side of the current one (+-30 s of clock drift).
DRIFT_STEPS = 1
SECRET_BYTES = 20
ISSUER = "RoadWatch"


def generate_secret() -> str:
    """A new random secret, base32 without padding (what authenticator apps expect)."""
    return base64.b32encode(secrets.token_bytes(SECRET_BYTES)).decode().rstrip("=")


def _key(secret_b32: str) -> bytes:
    padded = secret_b32.upper() + "=" * (-len(secret_b32) % 8)
    return base64.b32decode(padded)


def hotp(secret_b32: str, counter: int, digits: int = DIGITS) -> str:
    """RFC 4226 HOTP value for ``counter``."""
    digest = hmac.new(_key(secret_b32), struct.pack(">Q", counter), hashlib.sha1).digest()
    offset = digest[-1] & 0x0F
    value = struct.unpack(">I", digest[offset : offset + 4])[0] & 0x7FFFFFFF
    return f"{value % 10**digits:0{digits}d}"


def current_step(now: float | None = None) -> int:
    return int((time.time() if now is None else now) // PERIOD_SECONDS)


def verify(
    secret_b32: str, code: str, *, last_step: int | None, now: float | None = None
) -> int | None:
    """Return the matched time step, or ``None``.

    Only steps greater than ``last_step`` are accepted (replay protection); store the
    returned step as the new ``last_step``.
    """
    if len(code) != DIGITS or not code.isdigit():
        return None
    step = current_step(now)
    matched: int | None = None
    for candidate in range(step - DRIFT_STEPS, step + DRIFT_STEPS + 1):
        # Compare every candidate (no early exit) so timing does not reveal which matched.
        if hmac.compare_digest(hotp(secret_b32, candidate), code) and (
            last_step is None or candidate > last_step
        ):
            matched = candidate
    return matched


def provisioning_uri(secret_b32: str, account_name: str, issuer: str = ISSUER) -> str:
    """``otpauth://`` URI for the enrolment QR code (Key Uri Format)."""
    label = quote(f"{issuer}:{account_name}", safe="")
    query = urlencode(
        {
            "secret": secret_b32,
            "issuer": issuer,
            "algorithm": "SHA1",
            "digits": DIGITS,
            "period": PERIOD_SECONDS,
        }
    )
    return f"otpauth://totp/{label}?{query}"
