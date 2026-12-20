"""Health-check response schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from rh.core.schemas import APIModel


class HealthOut(APIModel):
    status: Literal["ok"] = "ok"
    app: str
    version: str
    environment: str
    timestamp: datetime


class ReadinessChecks(APIModel):
    database: Literal["ok"]
    postgis: str
    rate_limiter: Literal["ok", "in-process"] = "in-process"


class ReadinessOut(APIModel):
    status: Literal["ok"] = "ok"
    checks: ReadinessChecks
    timestamp: datetime
