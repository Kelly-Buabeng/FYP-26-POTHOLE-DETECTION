"""Human-readable report references: ``RW-{YYYY}-{seq:06d}``, e.g. ``RW-2026-000123``.

The numeric part comes from the global ``report_reference_seq`` sequence, so it never
resets and is unique across years (the year is informational). Values consumed by
rolled-back transactions leave gaps, which is fine. Past 999999 the number simply gets
wider (``RW-2031-1000000``); the column allows 32 characters.

The year is the Africa/Accra calendar year of submission. Ghana is on GMT all year
(UTC+0, no daylight saving), so it equals the UTC year and no tz database is needed.
"""

from __future__ import annotations

import re
from datetime import UTC, datetime

from sqlalchemy.ext.asyncio import AsyncSession

from rh.modules.reports.models import report_reference_seq

REFERENCE_PREFIX = "RW"
#: Length of ``reports.reference``.
MAX_REFERENCE_LENGTH = 32
#: Matches a generated reference in any letter case (normalise with ``.upper()``).
REFERENCE_RE = re.compile(r"^RW-\d{4}-\d{6,}$", re.IGNORECASE)


def format_reference(year: int, number: int) -> str:
    return f"{REFERENCE_PREFIX}-{year:04d}-{number:06d}"


def accra_year(moment: datetime) -> int:
    """Calendar year in Africa/Accra (= UTC) of ``moment``."""
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=UTC)
    return moment.astimezone(UTC).year


async def next_reference(session: AsyncSession, submitted_at: datetime) -> str:
    """Allocate the next reference for a report submitted at ``submitted_at``."""
    number = await session.scalar(report_reference_seq.next_value())
    return format_reference(accra_year(submitted_at), int(number))


def is_reference(value: str) -> bool:
    return bool(REFERENCE_RE.match(value))
