"""Purpose-bound keys derived from the server secret, and authenticated encryption.

Every cryptographic use of a server secret gets its **own** key, derived from
``DATA_ENCRYPTION_KEY`` with HKDF-SHA256 and a distinct ``info`` label (key separation,
RFC 5869), so no two purposes share key material and none shares it with JWT signing
(closes D-08 of docs/security/SECURITY_REVIEW.md). Outside production an empty
``DATA_ENCRYPTION_KEY`` falls back to ``JWT_SECRET_KEY`` (still separated by HKDF)::

    from rh.core.keys import KeyPurpose, derive_key

    key = derive_key(KeyPurpose.OTP_HMAC)          # 32 bytes

:func:`encrypt` / :func:`decrypt` protect small secrets at rest (TOTP seeds) with
AES-256-GCM. ``associated_data`` binds a ciphertext to its owner (e.g. the user id), so
a value copied into another row does not decrypt.
"""

from __future__ import annotations

import base64
import os
from enum import StrEnum
from functools import lru_cache

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

from rh.core.config import get_settings

_CIPHERTEXT_VERSION = "v1"
_NONCE_BYTES = 12


class KeyPurpose(StrEnum):
    OTP_HMAC = "roadwatch/otp-code-hmac/v1"
    TOTP_SECRET_ENCRYPTION = "roadwatch/totp-secret-encryption/v1"  # noqa: S105 - a label
    RECOVERY_CODE_HMAC = "roadwatch/mfa-recovery-code-hmac/v1"
    ACCOUNT_CODE_HMAC = "roadwatch/account-code-hmac/v1"
    ENQUIRY_IP_HMAC = "roadwatch/enquiry-ip-hmac/v1"


@lru_cache(maxsize=32)
def _derive(master: str, purpose: str) -> bytes:
    return HKDF(algorithm=hashes.SHA256(), length=32, salt=None, info=purpose.encode()).derive(
        master.encode()
    )


def derive_key(purpose: KeyPurpose) -> bytes:
    """The 32-byte key for ``purpose`` (from ``DATA_ENCRYPTION_KEY``, see module doc).

    Changing ``DATA_ENCRYPTION_KEY`` makes stored TOTP secrets unreadable (staff are
    asked to reset two-step login) and pending SMS codes invalid.
    """
    settings = get_settings()
    return _derive(settings.data_encryption_key or settings.jwt_secret_key, purpose.value)


class DecryptionError(Exception):
    """The ciphertext is malformed, was tampered with, or belongs to another owner/key."""


def encrypt(plaintext: bytes, *, purpose: KeyPurpose, associated_data: bytes) -> str:
    """AES-256-GCM encrypt; returns ``"v1:<base64(nonce + ciphertext + tag)>"``."""
    nonce = os.urandom(_NONCE_BYTES)
    sealed = AESGCM(derive_key(purpose)).encrypt(nonce, plaintext, associated_data)
    return f"{_CIPHERTEXT_VERSION}:{base64.b64encode(nonce + sealed).decode()}"


def decrypt(token: str, *, purpose: KeyPurpose, associated_data: bytes) -> bytes:
    """Reverse :func:`encrypt`; raises :class:`DecryptionError` on any problem."""
    version, _, payload = token.partition(":")
    if version != _CIPHERTEXT_VERSION:
        raise DecryptionError("unknown ciphertext version")
    try:
        raw = base64.b64decode(payload, validate=True)
        return AESGCM(derive_key(purpose)).decrypt(
            raw[:_NONCE_BYTES], raw[_NONCE_BYTES:], associated_data
        )
    except (ValueError, InvalidTag) as exc:
        raise DecryptionError("cannot decrypt") from exc
