"""RW-SEC-09: failed-login audit rows must not store raw identifiers (PII / mistyped
passwords)."""

from __future__ import annotations

import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from rh.modules.audit.models import AuditLog
from rh.modules.auth.service import mask_identifier
from rh.seed import seed_rbac


@pytest.fixture(autouse=True)
async def _rbac(db_session: AsyncSession) -> None:
    await seed_rbac(db_session)


async def _failed_login_details(session: AsyncSession) -> list[dict]:
    rows = await session.scalars(select(AuditLog).where(AuditLog.action == "auth.login_failed"))
    return [row.details or {} for row in rows]


async def test_failed_login_audit_masks_identifier(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    for identifier in ("kwame.nkrumah@example.com", "+233241234567", "MyS3cretPassw0rd!"):
        response = await client.post(
            "/api/v1/auth/login", json={"identifier": identifier, "password": "wrong password!"}
        )
        assert response.status_code == 401
    stored = " ".join(str(d) for d in await _failed_login_details(db_session))
    assert "kwame.nkrumah" not in stored
    assert "+233241234567" not in stored
    assert "MyS3cretPassw0rd!" not in stored
    # The domain is kept for abuse analysis (compared via the masking function, not a
    # hard-coded domain substring).
    assert mask_identifier("kwame.nkrumah@example.com") in stored


def test_mask_identifier() -> None:
    assert mask_identifier("kwame.nkrumah@example.com") == "k***@example.com"
    assert mask_identifier("+233241234567") == "+233******567"
    assert mask_identifier("not-an-identifier") == "***"
    assert mask_identifier("") == "***"
