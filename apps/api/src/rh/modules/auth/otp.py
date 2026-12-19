"""One-time SMS codes: generation and hashing.

Why HMAC-SHA256 (with a key derived from ``JWT_SECRET_KEY`` for this purpose only,
``rh.core.keys.KeyPurpose.OTP_HMAC``) instead of Argon2 for codes:

* A 6-digit code has only 10^6 values, so a slow hash adds little: an attacker
  with a stolen ``otp_codes`` row could still try every code. What protects a leaked
  row is a **server-side secret** - without ``JWT_SECRET_KEY`` the HMAC cannot be
  brute-forced at all - plus the 5-minute expiry and 5-attempt limit online.
* Verification is a cheap constant-time compare (``hmac.compare_digest``), so the
  OTP endpoints don't burn ~50 ms of Argon2 CPU per request (cheap to abuse).
* The phone number and purpose are part of the MAC input, so a hash cannot be
  replayed for another phone/purpose.

Rotating ``JWT_SECRET_KEY`` invalidates outstanding codes (and all tokens), which
is acceptable for 5-minute codes. The HMAC key is derived with HKDF, so it never equals
the JWT signing key (key separation).
"""

from __future__ import annotations

import hashlib
import hmac
import secrets

from rh.core.keys import KeyPurpose, derive_key

OTP_LENGTH = 6


def generate_code() -> str:
    """A uniformly random 6-digit code (``secrets``, not ``random``)."""
    return f"{secrets.randbelow(10**OTP_LENGTH):0{OTP_LENGTH}d}"


def hash_code(phone: str, purpose: str, code: str) -> str:
    key = derive_key(KeyPurpose.OTP_HMAC)
    message = f"otp:v1:{purpose}:{phone}:{code}".encode()
    return hmac.new(key, message, hashlib.sha256).hexdigest()


def verify_code(phone: str, purpose: str, code: str, code_hash: str) -> bool:
    return hmac.compare_digest(hash_code(phone, purpose, code), code_hash)
