"""Password policy and email/phone normalisation shared by auth and users.

Policy (PLAN.md §9, OWASP ASVS L2 V2.1): at least ``PASSWORD_MIN_LENGTH`` (default 10)
and at most 128 characters, and not made only of digits. Length beats composition
rules; common and breached passwords are refused by
``rh.modules.auth.breached`` (async, in the services).
"""

from __future__ import annotations

import re
from functools import cache
from typing import Annotated

from pydantic import StringConstraints

from rh.core.config import get_settings
from rh.core.security import hash_password, verify_password

PASSWORD_MAX_LENGTH = 128
EMAIL_MAX_LENGTH = 320
EMAIL_PATTERN = re.compile(r"^[^@\s]{1,64}@[^@\s]+\.[^@\s.]{2,}$")
E164_PATTERN = re.compile(r"^\+[1-9][0-9]{6,14}$")
_PHONE_SEPARATORS = re.compile(r"[\s\-().]")

#: Password field type: never whitespace-stripped (RequestModel strips other strings).
Password = Annotated[
    str, StringConstraints(strip_whitespace=False, min_length=1, max_length=PASSWORD_MAX_LENGTH)
]


def check_password_policy(password: str) -> str:
    """Return ``password`` unchanged or raise ``ValueError`` (for Pydantic validators)."""
    min_length = get_settings().password_min_length
    if len(password) < min_length:
        raise ValueError(f"Password must be at least {min_length} characters long.")
    if len(password) > PASSWORD_MAX_LENGTH:
        raise ValueError(f"Password must be at most {PASSWORD_MAX_LENGTH} characters long.")
    if password.isdigit():
        raise ValueError("Password must not consist only of digits.")
    return password


def normalize_phone(value: str) -> str:
    """Strip spaces/dashes/brackets and require E.164 (``+233241234567``)."""
    phone = _PHONE_SEPARATORS.sub("", value)
    if not E164_PATTERN.match(phone):
        raise ValueError("Phone number must be in international E.164 format, e.g. +233241234567.")
    return phone


def normalize_email(value: str) -> str:
    """Lowercase + basic shape check (``local@domain.tld``); raises ``ValueError``.

    Deliberately pragmatic (no ``email-validator`` dependency): real ownership is
    proven by an email verification flow later.
    """
    email = value.strip().lower()
    if len(email) > EMAIL_MAX_LENGTH or not EMAIL_PATTERN.match(email):
        raise ValueError("Enter a valid email address.")
    return email


@cache
def _dummy_hash() -> str:
    return hash_password("dummy-password-for-timing-equalisation")


def dummy_verify(password: str) -> None:
    """Spend the same time as a real verification (unknown user / no password set)."""
    verify_password(password, _dummy_hash())
