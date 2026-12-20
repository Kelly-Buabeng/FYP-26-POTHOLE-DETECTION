"""Backend vs web audit, work package 7: the public enquiry form (F-34).

The body replays ``publication/enquiry.tsx``: ``{email, topic, message}``.
"""

from __future__ import annotations

from typing import Any

import pytest
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from rh.core.config import get_settings
from rh.modules.enquiries.models import Enquiry

URL = "/api/v1/web/enquiries"


def form(**overrides: Any) -> dict[str, Any]:
    return {
        "email": "Ama@Example.test",
        "topic": "Accessibility",
        "message": "Can the map read out street names?",
        **overrides,
    }


async def stored(db: AsyncSession) -> int:
    return int(await db.scalar(select(func.count()).select_from(Enquiry)) or 0)


async def test_enquiry_is_stored(client: AsyncClient, db_session: AsyncSession) -> None:
    response = await client.post(URL, json=form())
    assert response.status_code == 202 and response.json() == {"status": "accepted"}
    row = await db_session.scalar(select(Enquiry))
    assert row is not None
    assert (row.email, row.topic) == ("ama@example.test", "Accessibility")
    assert row.ip_hash is not None and len(row.ip_hash) == 64 and "127.0.0.1" not in row.ip_hash


async def test_honeypot_answers_alike_but_stores_nothing(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    response = await client.post(URL, json=form(website="http://spam.example"))
    assert response.status_code == 202 and response.json() == {"status": "accepted"}
    assert await stored(db_session) == 0


@pytest.mark.parametrize(
    ("change", "error"),
    [
        ({"topic": "Complaint"}, "VALIDATION_ERROR"),
        ({"message": "   "}, "VALIDATION_ERROR"),
        ({"message": "x" * 2001}, "VALIDATION_ERROR"),
        ({"email": "not-an-email"}, "VALIDATION_ERROR"),
        ({"ownerId": "00000000-0000-0000-0000-000000000001"}, "VALIDATION_ERROR"),
        (
            {"message": "see http://a.example http://b.example www.c.example"},
            "TOO_MANY_LINKS",
        ),
    ],
)
async def test_bad_enquiries(
    client: AsyncClient, db_session: AsyncSession, change: dict[str, Any], error: str
) -> None:
    response = await client.post(URL, json=form(**change))
    assert response.status_code == 422, response.text
    assert response.json()["error"]["code"] == error
    assert await stored(db_session) == 0


async def test_rate_limits(client: AsyncClient, app: FastAPI, db_session: AsyncSession) -> None:
    settings = get_settings().model_copy(update={"rate_limit_enquiry_ip": "4/3600"})
    app.dependency_overrides[get_settings] = lambda: settings
    # Per address: 3 an hour.
    for _ in range(3):
        assert (await client.post(URL, json=form())).status_code == 202
    same_address = await client.post(URL, json=form())
    assert same_address.status_code == 429 and "retry-after" in same_address.headers
    # Per IP: 4 an hour, whatever the address.
    other = await client.post(URL, json=form(email="kofi@example.test"))
    assert other.status_code == 429
    assert await stored(db_session) == 3


async def test_control_characters_are_stripped(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    nul = await client.post(URL, json=form(message="Hello\x00"))
    assert nul.status_code == 422  # the shared request model refuses NUL outright
    response = await client.post(URL, json=form(message="Hello\x1b there\x07"))
    assert response.status_code == 202, response.text
    row = await db_session.scalar(select(Enquiry))
    assert row is not None and row.message == "Hello there"
