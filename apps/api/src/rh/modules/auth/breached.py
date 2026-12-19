"""Refuse passwords that are known to be breached or trivially guessable (ASVS 2.1.7,
review item D-07).

Two layers, selected by ``PASSWORD_BREACH_CHECK``:

* ``local`` - a built-in list of very common passwords that pass the length rule
  (``password123``, ``qwertyuiop``...) and words tied to this service (``roadwatch``).
  No network. Default outside production.
* ``hibp`` - the local list, then the Have I Been Pwned "Pwned Passwords" range API
  with k-anonymity: only the first 5 hex characters of the password's SHA-1 leave the
  server (``GET https://api.pwnedpasswords.com/range/<5 chars>`` with ``Add-Padding``
  so the response size does not reveal the prefix either); the match is done locally.
  The password itself, and its full hash, are never sent. Default in production. The
  API host must be reachable from the server.
* ``off`` - no check.

If the HIBP API cannot be reached or answers badly, the check **fails open** (the
password is accepted, a warning is logged): a third-party outage must not stop people
from registering, and the local list and length rules still apply.
"""

from __future__ import annotations

import asyncio
import hashlib
import logging
import re
import urllib.request
from typing import Literal

from rh.core.config import Settings, get_settings
from rh.core.errors import ValidationAppError

logger = logging.getLogger(__name__)

HIBP_RANGE_URL = "https://api.pwnedpasswords.com/range/"
HIBP_TIMEOUT_SECONDS = 3.0
_USER_AGENT = "RoadWatch-API-password-check"

#: Common passwords that satisfy the length/digits rule, plus service-specific words.
#: Compared case-insensitively after removing spaces.
_COMMON = frozenset(
    {
        "password123",
        "password1234",
        "password12345",
        "password!",
        "password1!",
        "password@123",
        "passw0rd123",
        "p@ssw0rd123",
        "qwertyuiop",
        "qwerty12345",
        "qwerty123456",
        "qwertyuiop1",
        "1q2w3e4r5t",
        "1q2w3e4r5t6y",
        "q1w2e3r4t5",
        "zaq12wsxcde3",
        "asdfghjkl1",
        "asdfghjkl;",
        "abcdefghij",
        "abcdefghijk",
        "abc1234567",
        "abcd123456",
        "a1234567890",
        "1234567890a",
        "123456789a",
        "123456789abc",
        "iloveyou123",
        "iloveyou12",
        "princess123",
        "football123",
        "baseball123",
        "sunshine123",
        "welcome123",
        "welcome1234",
        "letmein123",
        "trustno1234",
        "dragon12345",
        "monkey12345",
        "superman123",
        "michael123",
        "jesus12345",
        "jesuschrist",
        "godisgood1",
        "blessing123",
        "changeme123",
        "administrator",
        "admin12345",
        "admin@1234",
        "ghana12345",
        "ghana123456",
        "accra12345",
        "accra123456",
        "roadwatch",
        "roadwatch1",
        "roadwatch123",
        "roadwatch2026",
        "pothole123",
        "potholes123",
    }
)

BreachMode = Literal["off", "local", "hibp"]


def effective_mode(settings: Settings) -> BreachMode:
    """``PASSWORD_BREACH_CHECK``, or ``hibp`` in production / ``local`` elsewhere."""
    if settings.password_breach_check:
        return settings.password_breach_check
    return "hibp" if settings.is_production else "local"


def is_common(password: str) -> bool:
    return "".join(password.split()).lower() in _COMMON


_HEX_PREFIX = re.compile(r"[0-9A-F]{5}")


def _fetch_range(prefix: str) -> str:
    # The URL is a fixed https:// constant and the prefix is checked to be exactly
    # five hex characters, so no other scheme or host can be reached (bandit B310).
    if not _HEX_PREFIX.fullmatch(prefix):
        raise ValueError("hash prefix must be 5 uppercase hex characters")
    request = urllib.request.Request(  # noqa: S310
        HIBP_RANGE_URL + prefix,
        headers={"Add-Padding": "true", "User-Agent": _USER_AGENT},
    )
    with urllib.request.urlopen(request, timeout=HIBP_TIMEOUT_SECONDS) as response:  # noqa: S310  # nosec B310
        return str(response.read().decode("utf-8"))


async def breach_count(password: str) -> int | None:
    """Times ``password`` appears in Pwned Passwords, or ``None`` if the API failed."""
    digest = hashlib.sha1(password.encode("utf-8"), usedforsecurity=False).hexdigest().upper()
    prefix, suffix = digest[:5], digest[5:]
    try:
        body = await asyncio.to_thread(_fetch_range, prefix)
    except Exception as exc:  # network, timeout, HTTP error
        logger.warning("password breach check unavailable", extra={"error": type(exc).__name__})
        return None
    for line in body.splitlines():
        candidate, _, count = line.strip().partition(":")
        if candidate == suffix:
            try:
                return int(count)  # padding entries have count 0
            except ValueError:
                return None
    return 0


async def ensure_not_breached(
    password: str, *, field: str, settings: Settings | None = None
) -> None:
    """422 ``PASSWORD_BREACHED`` when ``password`` is common or known breached."""
    settings = settings or get_settings()
    mode = effective_mode(settings)
    if mode == "off":
        return
    breached = is_common(password)
    if not breached and mode == "hibp":
        count = await breach_count(password)
        breached = count is not None and count > 0
    if breached:
        raise ValidationAppError(
            "This password is too common or has appeared in a data breach. Choose another.",
            code="PASSWORD_BREACHED",
            details=[{"field": field, "message": "Known breached or common password."}],
        )
