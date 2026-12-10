"""Health endpoints.

* ``GET /health``              - bare liveness probe for load balancers (root).
* ``GET /api/v1/health``       - liveness with app metadata.
* ``GET /api/v1/health/ready`` - readiness: database + PostGIS reachable (503 otherwise).
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends

from rh import __version__
from rh.core.config import Settings, get_settings
from rh.core.db import SessionDep
from rh.core.schemas import ErrorResponse
from rh.modules.health import service
from rh.modules.health.schemas import HealthOut, ReadinessChecks, ReadinessOut

router = APIRouter(prefix="/health", tags=["health"])
root_router = APIRouter(tags=["health"])

SettingsDep = Annotated[Settings, Depends(get_settings)]


def _liveness(settings: Settings) -> HealthOut:
    return HealthOut(
        app=settings.app_name,
        version=__version__,
        environment=settings.environment,
        timestamp=datetime.now(UTC),
    )


@router.get("", response_model=HealthOut, summary="Liveness check")
async def health(settings: SettingsDep) -> HealthOut:
    """Returns 200 while the process is up. Does not touch the database."""
    return _liveness(settings)


@router.get(
    "/ready",
    response_model=ReadinessOut,
    summary="Readiness check",
    responses={503: {"model": ErrorResponse, "description": "Database or PostGIS unavailable."}},
)
async def ready(session: SessionDep) -> ReadinessOut:
    """Checks the database (`SELECT 1`) and PostGIS (`SELECT postgis_version()`)."""
    postgis_version = await service.check_database(session)
    return ReadinessOut(
        checks=ReadinessChecks(database="ok", postgis=postgis_version),
        timestamp=datetime.now(UTC),
    )


@root_router.get("/health", response_model=HealthOut, summary="Load-balancer liveness probe")
async def root_health(settings: SettingsDep) -> HealthOut:
    return _liveness(settings)
