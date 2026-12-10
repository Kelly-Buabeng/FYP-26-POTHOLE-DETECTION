"""GET /api/v1/report-categories."""

from __future__ import annotations

from httpx import AsyncClient
from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession

from rh.modules.reports.models import ReportCategory
from rh.seed import seed_categories

URL = "/api/v1/report-categories"


async def test_category_tree_is_public_and_ordered(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    await seed_categories(db_session)

    response = await client.get(URL)

    assert response.status_code == 200
    body = response.json()
    codes = [c["code"] for c in body]
    assert codes[:3] == ["pothole", "traffic_signal", "obstruction"]
    assert all("." not in code for code in codes)

    pothole = body[0]
    assert set(pothole) == {
        "id",
        "code",
        "name",
        "description",
        "requires_photo",
        "expires_after_hours",
        "default_priority",
        "subcategories",
    }
    assert pothole["requires_photo"] is True
    assert pothole["default_priority"] == "medium"
    assert [s["code"] for s in pothole["subcategories"]] == [
        "pothole.small",
        "pothole.large",
        "pothole.cluster",
        "pothole.road_collapse",
    ]
    assert pothole["subcategories"][3]["default_priority"] == "critical"
    assert "subcategories" not in pothole["subcategories"][0]

    obstruction = next(c for c in body if c["code"] == "obstruction")
    assert obstruction["expires_after_hours"] == 6


async def test_inactive_categories_are_hidden(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    await seed_categories(db_session)
    await db_session.execute(
        update(ReportCategory)
        .where(ReportCategory.code.in_(["accident", "pothole.small"]))
        .values(is_active=False)
    )

    body = (await client.get(URL)).json()

    codes = [c["code"] for c in body]
    assert "accident" not in codes
    pothole = next(c for c in body if c["code"] == "pothole")
    assert "pothole.small" not in [s["code"] for s in pothole["subcategories"]]
