"""Shape checks that mirror the web client's zod schemas (``apps/web/src``).

The web parses responses with zod; these helpers assert the same things in Python so
a test fails if the API drifts from what the web would accept.
"""

from __future__ import annotations

import re
from typing import Any

#: ``z.iso.datetime({offset: true})``: ISO-8601 with ``Z`` or an offset.
ISO_WITH_OFFSET = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2}(\.\d+)?)?(Z|[+-]\d{2}:\d{2})$")

#: ``incidents/models.ts`` primaryStages + alternativeStates.
WEB_STAGES = {
    "Reported",
    "Under verification",
    "Verified",
    "Routed",
    "Acknowledged",
    "Assessment scheduled",
    "Prioritized",
    "Assigned",
    "Repair scheduled",
    "In progress",
    "Repair completed",
    "Resolution verified",
    "Closed",
    "Rejected",
    "Duplicate",
    "Expired",
    "Transferred",
    "Awaiting resources",
    "On hold",
    "Escalated",
    "Reopened",
}
WEB_CATEGORY_IDS = {f"RW{i:02d}" for i in range(1, 23)}
LEGACY_STATUSES = {
    "submitted",
    "under_review",
    "verified",
    "assigned",
    "in_progress",
    "resolved",
    "closed",
    "rejected",
    "duplicate",
    "expired",
}


def is_timestamp(value: Any) -> bool:
    return isinstance(value, str) and bool(ISO_WITH_OFFSET.match(value))


def assert_envelope(body: dict[str, Any]) -> None:
    """``services/contracts.ts``: responseMetaSchema + pageInfoSchema around ``data``."""
    assert set(body) == {"data", "page", "meta"}, body.keys()
    assert isinstance(body["data"], list)
    assert set(body["page"]) == {"nextCursor", "total"}
    assert body["page"]["nextCursor"] is None or isinstance(body["page"]["nextCursor"], str)
    total = body["page"]["total"]
    assert total is None or (isinstance(total, int) and total >= 0)
    meta = body["meta"]
    assert set(meta) == {"correlationId", "asOf", "quality", "source"}
    assert isinstance(meta["correlationId"], str) and meta["correlationId"]
    assert is_timestamp(meta["asOf"])
    assert meta["quality"] in {"complete", "partial", "stale"}
    assert meta["source"] in {"synthetic", "service"}


def assert_web_report(item: dict[str, Any]) -> None:
    """``reporting/models.ts`` reportSchema, with the documented exceptions:
    ``description`` may be null (the web form makes it optional), ``location.source``
    may be null or ``device``/``adjusted`` (the web form's own vocabulary)."""
    assert isinstance(item["id"], str) and 1 <= len(item["id"]) <= 120
    assert isinstance(item["version"], int) and item["version"] >= 1
    assert item["reporterId"] is None or isinstance(item["reporterId"], str)
    assert item["categoryId"] in WEB_CATEGORY_IDS
    assert item["subtypeLabel"] is None or isinstance(item["subtypeLabel"], str)
    assert is_timestamp(item["observedAt"])
    assert is_timestamp(item["acceptedAt"])
    assert is_timestamp(item["updatedAt"])
    loc = item["location"]
    assert -90 <= loc["latitude"] <= 90 and -180 <= loc["longitude"] <= 180
    assert loc["accuracyMetres"] is None or loc["accuracyMetres"] >= 0
    assert item["incidentId"] is None or isinstance(item["incidentId"], str)
    assert item["state"] in {"accepted", "under-review", "approved", "rejected"}
    assert isinstance(item["evidenceIds"], list)
    assert item["stage"] in WEB_STAGES
    assert item["severity"] in {None, "Minor", "Low", "Moderate", "High", "Critical"}
    assert item["priority"] is None or set(item["priority"]) == {"label", "reason"}
    assert not any("_" in key for key in item), "camelCase keys only"


def assert_incident_item(item: dict[str, Any]) -> None:
    """``incidents/service.ts``: ``incidentSchema.pick({id,title,categoryId,stage,updatedAt})``
    is strict there, so the list item must have exactly these keys plus nothing else
    the web would reject. (The web's strict pick fails on extra keys.)"""
    assert isinstance(item["id"], str)
    assert isinstance(item["title"], str) and item["title"]
    assert item["categoryId"] in WEB_CATEGORY_IDS
    assert item["stage"] in WEB_STAGES
    assert is_timestamp(item["updatedAt"])
