"""POST /api/v1/reports."""

from __future__ import annotations

import re
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from rh.core.config import Settings, get_settings
from rh.core.security import create_access_token
from rh.modules.audit.models import AuditLog
from rh.modules.media.models import ReportMedia
from rh.modules.reports.models import Report, ReportStatusHistory
from rh.modules.reports.references import format_reference
from rh.seed import seed_categories
from tests.factories import (
    auth_headers,
    create_media,
    create_report,
    create_user,
    use_local_storage,
)

URL = "/api/v1/reports"
UG_CAMPUS = {"latitude": 5.6505, "longitude": -0.1962, "accuracy_m": 8.5}


def payload(**overrides: Any) -> dict[str, Any]:
    body: dict[str, Any] = {
        "category": "pothole",
        "description": "  Deep pothole near the main gate  ",
        "location": dict(UG_CAMPUS),
        "location_description": "Main gate, Legon",
    }
    body.update(overrides)
    return body


@pytest.fixture(autouse=True)
async def _categories(app: FastAPI, db_session: AsyncSession, tmp_path: Path) -> None:
    await seed_categories(db_session)
    use_local_storage(app, tmp_path)


async def test_create_report_happy_path(client: AsyncClient, db_session: AsyncSession) -> None:
    citizen = await create_user(db_session)
    captured = (datetime.now(UTC) - timedelta(minutes=3)).isoformat()

    response = await client.post(
        URL,
        json=payload(subcategory="pothole.large", captured_at=captured),
        headers={**auth_headers(citizen), "X-Client-Platform": "mobile"},
    )

    assert response.status_code == 201, response.text
    body = response.json()
    year = datetime.now(UTC).year
    assert re.fullmatch(rf"RW-{year}-\d{{6}}", body["reference"])
    assert body["status"] == "submitted"
    assert body["priority"] == "high"  # pothole.large overrides pothole's medium
    assert body["source"] == "mobile"
    assert body["category"] == {"code": "pothole", "name": "Pothole"}
    assert body["subcategory"] == {"code": "pothole.large", "name": "Large pothole"}
    assert body["description"] == "Deep pothole near the main gate"
    assert body["location"] == UG_CAMPUS
    assert body["location_description"] == "Main gate, Legon"
    assert body["media"] == []
    assert body["assigned_agency"] is None
    assert body["reporter_id"] is None  # owner view
    assert body["captured_at"] is not None
    assert body["submitted_at"] and body["updated_at"]

    report = await db_session.scalar(select(Report).where(Report.id == uuid.UUID(body["id"])))
    assert report is not None
    assert report.reporter_id == citizen.id
    assert float(report.latitude) == 5.6505

    history = (
        (
            await db_session.execute(
                select(ReportStatusHistory).where(ReportStatusHistory.report_id == report.id)
            )
        )
        .scalars()
        .all()
    )
    assert [(h.from_status, h.to_status.value, h.changed_by_id) for h in history] == [
        (None, "submitted", citizen.id)
    ]

    audit = await db_session.scalar(
        select(AuditLog).where(
            AuditLog.action == "report.created", AuditLog.entity_id == body["id"]
        )
    )
    assert audit is not None
    assert audit.actor_user_id == citizen.id
    assert audit.details is not None
    assert audit.details["reference"] == body["reference"]


async def test_priority_from_category_and_default_source(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    citizen = await create_user(db_session)

    response = await client.post(
        URL,
        json=payload(category="traffic_signal", description=None),
        headers=auth_headers(citizen),
    )

    assert response.status_code == 201, response.text
    body = response.json()
    assert body["priority"] == "high"
    assert body["source"] == "api"
    assert body["description"] is None
    assert body["subcategory"] is None


async def test_references_are_sequential(client: AsyncClient, db_session: AsyncSession) -> None:
    citizen = await create_user(db_session)
    first = (await client.post(URL, json=payload(), headers=auth_headers(citizen))).json()
    second = (await client.post(URL, json=payload(), headers=auth_headers(citizen))).json()
    n1 = int(first["reference"].rsplit("-", 1)[1])
    n2 = int(second["reference"].rsplit("-", 1)[1])
    assert n2 == n1 + 1
    assert format_reference(2026, 123) == "RW-2026-000123"


async def test_short_subcategory_code_is_accepted(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    citizen = await create_user(db_session)
    response = await client.post(
        URL, json=payload(subcategory="road_collapse"), headers=auth_headers(citizen)
    )
    assert response.status_code == 201, response.text
    assert response.json()["subcategory"]["code"] == "pothole.road_collapse"
    assert response.json()["priority"] == "critical"


async def test_idempotent_retry_returns_existing_report(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    citizen = await create_user(db_session)
    body = payload(client_request_id="c0ffee-123")

    first = await client.post(URL, json=body, headers=auth_headers(citizen))
    second = await client.post(URL, json=body, headers=auth_headers(citizen))

    assert first.status_code == 201
    assert second.status_code == 200
    assert second.json()["id"] == first.json()["id"]
    assert second.json()["reference"] == first.json()["reference"]
    count = await db_session.scalar(
        select(func.count()).select_from(Report).where(Report.reporter_id == citizen.id)
    )
    assert count == 1

    # The key is per reporter: another user with the same key gets a new report.
    other = await create_user(db_session)
    third = await client.post(URL, json=body, headers=auth_headers(other))
    assert third.status_code == 201
    assert third.json()["id"] != first.json()["id"]


async def test_idempotency_race_resolved_by_unique_constraint(
    client: AsyncClient, db_session: AsyncSession, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A concurrent duplicate passes the first lookup; the unique constraint catches it."""
    from rh.modules.reports import service

    citizen = await create_user(db_session)
    body = payload(client_request_id="race-1")
    first = await client.post(URL, json=body, headers=auth_headers(citizen))
    assert first.status_code == 201

    real_lookup = service._find_by_client_request_id
    calls = {"n": 0}

    async def miss_once(*args: Any, **kwargs: Any) -> Report | None:
        calls["n"] += 1
        if calls["n"] == 1:
            return None  # simulate the other request not having committed yet
        return await real_lookup(*args, **kwargs)

    monkeypatch.setattr(service, "_find_by_client_request_id", miss_once)

    second = await client.post(URL, json=body, headers=auth_headers(citizen))

    assert second.status_code == 200, second.text
    assert second.json()["id"] == first.json()["id"]
    assert calls["n"] == 2


async def test_location_outside_ghana(client: AsyncClient, db_session: AsyncSession) -> None:
    citizen = await create_user(db_session)
    london = {"latitude": 51.5072, "longitude": -0.1276}

    response = await client.post(URL, json=payload(location=london), headers=auth_headers(citizen))

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "LOCATION_OUTSIDE_GHANA"


@pytest.mark.parametrize(
    ("overrides", "code"),
    [
        ({"subcategory": "traffic_signal.all_out"}, "INVALID_SUBCATEGORY"),
        ({"subcategory": "no_such_thing"}, "INVALID_SUBCATEGORY"),
        ({"category": "no_such_category"}, "INVALID_CATEGORY"),
        ({"category": "pothole.large"}, "INVALID_CATEGORY"),  # subtypes are not categories
    ],
)
async def test_invalid_category_or_subcategory(
    client: AsyncClient, db_session: AsyncSession, overrides: dict[str, Any], code: str
) -> None:
    citizen = await create_user(db_session)
    response = await client.post(URL, json=payload(**overrides), headers=auth_headers(citizen))
    assert response.status_code == 422
    assert response.json()["error"]["code"] == code


@pytest.mark.parametrize(
    "overrides",
    [
        {"unexpected": "field"},
        {"description": "x" * 1001},
        {"location_description": "x" * 256},
        {"location": {"latitude": 95, "longitude": 0}},
        {"location": {"latitude": 5.6}},
        {"captured_at": (datetime.now(UTC) + timedelta(hours=1)).isoformat()},
        # D-11: too old to describe the road today.
        {"captured_at": (datetime.now(UTC) - timedelta(days=31)).isoformat()},
        {"captured_at": "1970-01-01T00:00:00Z"},
        {"media_ids": [str(uuid.uuid4()) for _ in range(4)]},
        {"client_request_id": "x" * 65},
    ],
)
async def test_schema_validation(
    client: AsyncClient, db_session: AsyncSession, overrides: dict[str, Any]
) -> None:
    citizen = await create_user(db_session)
    response = await client.post(URL, json=payload(**overrides), headers=auth_headers(citizen))
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


async def test_missing_token_is_401(client: AsyncClient) -> None:
    response = await client.post(URL, json=payload())
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "NOT_AUTHENTICATED"


async def test_expired_token_is_401(client: AsyncClient, db_session: AsyncSession) -> None:
    citizen = await create_user(db_session)
    token = create_access_token(citizen.id, expires_delta=timedelta(seconds=-10))
    response = await client.post(URL, json=payload(), headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "TOKEN_EXPIRED"


async def test_user_without_create_permission_is_403(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    nobody = await create_user(db_session, roles=[])
    response = await client.post(URL, json=payload(), headers=auth_headers(nobody))
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "INSUFFICIENT_PERMISSIONS"


async def test_attach_own_uploaded_media(client: AsyncClient, db_session: AsyncSession) -> None:
    citizen = await create_user(db_session)
    media = await create_media(db_session, uploaded_by=citizen)

    response = await client.post(
        URL, json=payload(media_ids=[str(media.id)]), headers=auth_headers(citizen)
    )

    assert response.status_code == 201, response.text
    body = response.json()
    assert [m["id"] for m in body["media"]] == [str(media.id)]
    assert body["media"][0]["upload_status"] == "uploaded"
    assert body["media"][0]["url"] is None  # local backend does not serve files
    await db_session.refresh(media)
    assert str(media.report_id) == body["id"]


async def test_cannot_attach_someone_elses_media(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    citizen = await create_user(db_session)
    other = await create_user(db_session)
    theirs = await create_media(db_session, uploaded_by=other)

    response = await client.post(
        URL, json=payload(media_ids=[str(theirs.id)]), headers=auth_headers(citizen)
    )

    assert response.status_code == 422
    error = response.json()["error"]
    assert error["code"] == "INVALID_MEDIA"
    assert error["details"][0]["field"] == "body.media_ids.0"
    await db_session.refresh(theirs)
    assert theirs.report_id is None


async def test_cannot_attach_pending_unknown_or_attached_media(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    citizen = await create_user(db_session)
    pending = await create_media(db_session, uploaded_by=citizen, upload_status="pending")
    existing = await create_report(db_session, reporter=citizen)
    attached = await create_media(db_session, uploaded_by=citizen, report=existing)

    for media_id in (pending.id, attached.id, uuid.uuid4()):
        response = await client.post(
            URL, json=payload(media_ids=[str(media_id)]), headers=auth_headers(citizen)
        )
        assert response.status_code == 422, media_id
        assert response.json()["error"]["code"] == "INVALID_MEDIA"


async def test_photo_required_only_when_enabled(
    app: FastAPI, client: AsyncClient, db_session: AsyncSession, settings: Settings
) -> None:
    citizen = await create_user(db_session)

    # Default (REPORTS_REQUIRE_PHOTO=false): pothole without photo is accepted.
    response = await client.post(URL, json=payload(), headers=auth_headers(citizen))
    assert response.status_code == 201

    strict = settings.model_copy(update={"reports_require_photo": True})
    app.dependency_overrides[get_settings] = lambda: strict

    response = await client.post(URL, json=payload(), headers=auth_headers(citizen))
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "PHOTO_REQUIRED"

    # Categories without requires_photo are unaffected.
    response = await client.post(
        URL, json=payload(category="flooding"), headers=auth_headers(citizen)
    )
    assert response.status_code == 201

    media = await create_media(db_session, uploaded_by=citizen)
    response = await client.post(
        URL, json=payload(media_ids=[str(media.id)]), headers=auth_headers(citizen)
    )
    assert response.status_code == 201


async def test_media_row_stays_unattached_on_failure(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    citizen = await create_user(db_session)
    media = await create_media(db_session, uploaded_by=citizen)
    london = {"latitude": 51.5072, "longitude": -0.1276}

    response = await client.post(
        URL,
        json=payload(location=london, media_ids=[str(media.id)]),
        headers=auth_headers(citizen),
    )

    assert response.status_code == 422
    row = await db_session.scalar(select(ReportMedia).where(ReportMedia.id == media.id))
    assert row is not None and row.report_id is None
