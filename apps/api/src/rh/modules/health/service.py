"""Health checks against backing services."""

from __future__ import annotations

import logging
from typing import Literal

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from rh.core.errors import ServiceUnavailableError

logger = logging.getLogger(__name__)


async def check_database(session: AsyncSession) -> str:
    """Run ``SELECT 1`` and ``SELECT postgis_version()``; return the PostGIS version.

    Raises :class:`ServiceUnavailableError` (503) if either check fails.
    """
    try:
        await session.execute(text("SELECT 1"))
    except Exception as exc:
        logger.warning("readiness: database check failed", extra={"error": type(exc).__name__})
        raise ServiceUnavailableError(
            "Database is unavailable.",
            details=[{"field": "database", "message": "Database connection failed."}],
        ) from exc
    try:
        result = await session.execute(text("SELECT postgis_version()"))
        return str(result.scalar_one())
    except Exception as exc:
        logger.warning("readiness: postgis check failed", extra={"error": type(exc).__name__})
        raise ServiceUnavailableError(
            "PostGIS is unavailable.",
            details=[{"field": "postgis", "message": "PostGIS extension is not available."}],
        ) from exc


async def check_rate_limiter(limiter: object) -> Literal["ok", "in-process"]:
    """``"ok"`` when a shared (Redis) limiter answers ``PING``, ``"in-process"`` for the
    memory backend. Raises :class:`ServiceUnavailableError` (503) if Redis is down."""
    ping = getattr(limiter, "ping", None)
    if ping is None:
        return "in-process"
    try:
        await ping()
    except Exception as exc:
        logger.warning("readiness: redis check failed", extra={"error": type(exc).__name__})
        raise ServiceUnavailableError(
            "Rate limiter is unavailable.",
            details=[{"field": "redis", "message": "Redis connection failed."}],
        ) from exc
    return "ok"
