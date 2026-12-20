"""Backend vs web audit, work package 6: preferences, follows, saved areas and
notifications (F-27 without export/deletion, F-28).

Shapes follow ``citizen/service.ts`` (``Preferences``, ``AlertItem``) and
``notifications/models.ts`` (``Notification``).
"""

from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any

import pytest
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from rh.modules.reports.lifecycle import ReportStage
from rh.seed import seed_categories, seed_rbac
from tests.factories import auth_headers, create_agency, create_user, use_local_storage
from tests.test_web_wp3_actions import act, report_at, staff_in
from tests.test_web_wp4_incidents import verified_incident
from tests.web_shapes import assert_envelope

WEB = "/api/v1/web"
PREFS = f"{WEB}/users/me/preferences"
TOPICS = [
    "Report status",
    "Evidence request",
    "Maintenance",
    "Followed incident",
    "Saved area",
    "Announcement",
]
NOTIFICATION_KEYS = {
    "id",
    "recipientId",
    "messageKey",
    "topic",
    "text",
    "entityType",
    "entityId",
    "href",
    "createdAt",
    "readAt",
}


@pytest.fixture(autouse=True)
async def _seed(app: FastAPI, db_session: AsyncSession, tmp_path: Path) -> None:
    await seed_rbac(db_session)
    await seed_categories(db_session)
    use_local_storage(app, tmp_path)


async def notifications(client: AsyncClient, user: Any, **params: Any) -> dict[str, Any]:
    response = await client.get(f"{WEB}/notifications", params=params, headers=auth_headers(user))
    assert response.status_code == 200, response.text
    page = response.json()
    assert_envelope(page)
    return dict(page)


# ----------------------------------------------------------------------------- preferences


async def test_preferences_defaults_and_update(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    citizen = await create_user(db_session)
    defaults = await client.get(PREFS, headers=auth_headers(citizen))
    assert defaults.status_code == 200
    assert defaults.json() == {
        "location": True,
        "private": True,
        "topics": TOPICS,
        "savedAreas": [],
        "following": [],
    }
    updated = await client.patch(
        PREFS,
        json={"location": False, "topics": ["Announcement", "Report status", "Report status"]},
        headers=auth_headers(citizen),
    )
    assert updated.status_code == 200
    assert updated.json()["location"] is False and updated.json()["private"] is True
    assert updated.json()["topics"] == ["Report status", "Announcement"]
    again = await client.get(PREFS, headers=auth_headers(citizen))
    assert again.json() == updated.json()


@pytest.mark.parametrize(
    "body",
    [
        {"large": True},
        {"reduce": True},
        {"saveData": True},
        {"local": False},
        {"topics": ["Spam"]},
        {"ownerId": "00000000-0000-0000-0000-000000000001"},
        {"name": "x" * 300},
    ],
)
async def test_device_only_and_unknown_fields_rejected(
    client: AsyncClient, db_session: AsyncSession, body: dict[str, Any]
) -> None:
    citizen = await create_user(db_session)
    response = await client.patch(PREFS, json=body, headers=auth_headers(citizen))
    assert response.status_code == 422


async def test_preferences_need_sign_in(client: AsyncClient) -> None:
    assert (await client.get(PREFS)).status_code == 401


# ----------------------------------------------------------------------------- follows and areas


async def test_follow_and_saved_areas(client: AsyncClient, db_session: AsyncSession) -> None:
    body, _report, _officer = await verified_incident(client, db_session)
    citizen = await create_user(db_session)
    incident = body["incidentId"]

    for _ in range(2):  # idempotent
        followed = await client.put(
            f"{WEB}/users/me/follows/{incident}", headers=auth_headers(citizen)
        )
        assert followed.status_code == 204
    missing = await client.put(
        f"{WEB}/users/me/follows/{uuid.uuid4()}", headers=auth_headers(citizen)
    )
    assert missing.status_code == 404

    osu = await client.post(
        f"{WEB}/users/me/saved-areas", json={"name": "Osu"}, headers=auth_headers(citizen)
    )
    assert osu.status_code == 201
    same = await client.post(
        f"{WEB}/users/me/saved-areas", json={"name": "osu"}, headers=auth_headers(citizen)
    )
    assert same.json()["id"] == osu.json()["id"]

    prefs = (await client.get(PREFS, headers=auth_headers(citizen))).json()
    assert prefs["following"] == [incident]
    assert prefs["savedAreas"] == [{"id": osu.json()["id"], "name": "Osu"}]

    # Other people's rows are not reachable.
    other = await create_user(db_session)
    stolen = await client.delete(
        f"{WEB}/users/me/saved-areas/{osu.json()['id']}", headers=auth_headers(other)
    )
    assert stolen.status_code == 404
    assert (await client.get(PREFS, headers=auth_headers(other))).json()["savedAreas"] == []

    assert (
        await client.delete(f"{WEB}/users/me/follows/{incident}", headers=auth_headers(citizen))
    ).status_code == 204
    assert (
        await client.delete(
            f"{WEB}/users/me/saved-areas/{osu.json()['id']}", headers=auth_headers(citizen)
        )
    ).status_code == 204
    cleared = (await client.get(PREFS, headers=auth_headers(citizen))).json()
    assert cleared["following"] == [] and cleared["savedAreas"] == []


# ----------------------------------------------------------------------------- notifications


async def test_reporter_and_follower_notifications(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    agency, _ = await create_agency(db_session)
    officer = await staff_in(db_session, agency)
    supervisor = await staff_in(db_session, agency, role="supervisor")
    reporter = await create_user(db_session)
    follower = await create_user(db_session)
    report = await report_at(
        client, db_session, ReportStage.UNDER_VERIFICATION, agency, reporter=reporter
    )

    asked = await act(
        client, officer, report, "request-evidence", messageToReporter="Please add a landmark."
    )
    assert asked.status_code == 200
    verified = await act(client, officer, report, "verify", version=2)
    assert verified.status_code == 200
    incident = verified.json()["incidentId"]
    await client.put(f"{WEB}/users/me/follows/{incident}", headers=auth_headers(follower))
    routed = await act(client, supervisor, report, "stage", version=3, toStage="Routed")
    assert routed.status_code == 200

    mine = await notifications(client, reporter)
    items = mine["data"]
    assert [n["topic"] for n in items] == ["Report status", "Report status", "Evidence request"]
    for item in items:
        assert set(item) == NOTIFICATION_KEYS
        assert item["recipientId"] == str(reporter.id) and item["readAt"] is None
        assert "Checked the photo" not in item["text"]  # staff reasons never leak
    assert items[0]["text"] == f"{report.reference} · Sent to responsible authority"
    assert items[2]["text"] == f"{report.reference} · Please add a landmark."
    assert items[0]["href"] == f"reports/{report.id}"

    theirs = (await notifications(client, follower))["data"]
    assert [n["topic"] for n in theirs] == ["Followed incident"]
    assert theirs[0]["href"] == f"explore/incidents/{incident}"
    assert theirs[0]["text"].endswith("Sent to responsible authority")
    # Staff who acted get nothing.
    assert (await notifications(client, supervisor))["data"] == []


async def test_topic_preferences_are_respected(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    agency, _ = await create_agency(db_session)
    officer = await staff_in(db_session, agency)
    reporter = await create_user(db_session)
    await client.patch(PREFS, json={"topics": ["Announcement"]}, headers=auth_headers(reporter))
    report = await report_at(
        client, db_session, ReportStage.UNDER_VERIFICATION, agency, reporter=reporter
    )
    assert (await act(client, officer, report, "verify")).status_code == 200
    assert (await notifications(client, reporter))["data"] == []


async def test_read_state_paging_and_ownership(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    agency, _ = await create_agency(db_session)
    officer = await staff_in(db_session, agency)
    reporter = await create_user(db_session)
    report = await report_at(client, db_session, ReportStage.REPORTED, agency, reporter=reporter)
    steps = [
        ("stage", {"toStage": "Under verification"}),
        ("request-evidence", {"messageToReporter": "One more photo, please."}),
        ("verify", {}),
    ]
    for version, (action, fields) in enumerate(steps, start=1):
        assert (
            await act(client, officer, report, action, version=version, **fields)
        ).status_code == 200

    first = await notifications(client, reporter, limit=2)
    assert len(first["data"]) == 2 and first["page"]["total"] == 3
    rest = await notifications(client, reporter, limit=2, cursor=first["page"]["nextCursor"])
    assert len(rest["data"]) == 1 and rest["page"]["nextCursor"] is None
    ids = [n["id"] for n in first["data"] + rest["data"]]
    assert len(set(ids)) == 3

    stranger = await create_user(db_session)
    denied = await client.post(f"{WEB}/notifications/{ids[0]}/read", headers=auth_headers(stranger))
    assert denied.status_code == 404
    read = await client.post(f"{WEB}/notifications/{ids[0]}/read", headers=auth_headers(reporter))
    assert read.status_code == 200 and read.json()["readAt"] is not None
    unread = await notifications(client, reporter, unread="true")
    assert unread["page"]["total"] == 2
    all_read = await client.post(f"{WEB}/notifications/read-all", headers=auth_headers(reporter))
    assert all_read.json() == {"updated": 2}
    assert (await notifications(client, reporter, unread="true"))["data"] == []
    bad_cursor = await client.get(
        f"{WEB}/notifications", params={"cursor": "nope"}, headers=auth_headers(reporter)
    )
    assert bad_cursor.status_code == 422
