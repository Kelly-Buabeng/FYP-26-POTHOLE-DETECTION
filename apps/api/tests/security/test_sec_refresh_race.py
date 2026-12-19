"""Guard test: two concurrent refreshes with the same refresh token (real, separate
database transactions). ``SELECT ... FOR UPDATE`` must serialise them, so exactly one
gets a new token pair and the other is treated as reuse (OWASP API2)."""

from __future__ import annotations

import asyncio
import uuid

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker

from rh.core.errors import UnauthorizedError
from rh.modules.audit.models import AuditLog
from rh.modules.auth import service
from rh.modules.auth.models import RefreshToken
from rh.modules.auth.tokens import issue_token_pair
from rh.modules.users.models import User
from rh.modules.users.service import create_citizen
from rh.seed import seed_rbac


async def test_concurrent_refresh_with_one_token(db_engine: AsyncEngine) -> None:
    sessions = async_sessionmaker(db_engine, expire_on_commit=False)
    email = f"race-{uuid.uuid4().hex[:10]}@example.com"
    async with sessions() as setup:
        await seed_rbac(setup)
        user = await create_citizen(setup, email=email, password="correct horse battery")
        pair = await issue_token_pair(setup, user)
        await setup.commit()
        user_id = user.id

    async def attempt() -> str:
        async with sessions() as session:
            try:
                await service.refresh(session, pair.refresh_token)
            except UnauthorizedError as exc:
                return exc.code
            return "ok"

    try:
        results = sorted(await asyncio.gather(attempt(), attempt()))
        assert results == ["TOKEN_REUSED", "ok"], results
        async with sessions() as check:
            rows = (
                await check.scalars(select(RefreshToken).where(RefreshToken.user_id == user_id))
            ).all()
            # Reuse detection revoked the whole family, including the new token.
            assert rows and all(row.revoked_at is not None for row in rows)
    finally:
        async with sessions() as cleanup:
            # Committed rows are visible to other tests: remove everything we created.
            await cleanup.execute(delete(AuditLog).where(AuditLog.entity_id == str(user_id)))
            await cleanup.execute(delete(User).where(User.id == user_id))
            await cleanup.commit()
