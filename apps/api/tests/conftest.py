"""Shared pytest fixtures.

The suite runs against ``TEST_DATABASE_URL`` (never the dev database): before
anything else, this module points ``DATABASE_URL`` at the test database and sets
``ENVIRONMENT=test``.

Fixtures for later modules
--------------------------
* ``db_session`` - an ``AsyncSession`` bound to a connection whose outer
  transaction is rolled back after each test. ``session.commit()`` inside code
  under test only releases a SAVEPOINT, so tests stay isolated.
* ``app``       - a fresh ``create_app()`` whose ``get_session`` dependency yields
  that same ``db_session`` (so data you insert in a test is visible to the API).
* ``client``    - ``httpx.AsyncClient`` talking to ``app`` in-process.

Tables are created once per test session from ``Base.metadata`` (after
``import rh.models``), so new models only need to be imported in ``rh/models.py``.
"""

from __future__ import annotations

import os
from collections.abc import AsyncIterator

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine
from sqlalchemy.pool import NullPool

from rh.core.config import Settings, get_settings

# --- point the app at the test database before any engine is created ------------
os.environ["ENVIRONMENT"] = "test"
get_settings.cache_clear()
os.environ["DATABASE_URL"] = get_settings().test_database_url
get_settings.cache_clear()


@pytest.fixture(scope="session")
def settings() -> Settings:
    return get_settings()


@pytest.fixture(scope="session")
async def db_engine(settings: Settings) -> AsyncIterator[AsyncEngine]:
    import rh.models  # noqa: F401 - register every model on Base.metadata
    from rh.core.db import Base

    engine = create_async_engine(settings.database_url, poolclass=NullPool)
    async with engine.begin() as conn:
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis"))
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest.fixture
async def db_session(db_engine: AsyncEngine) -> AsyncIterator[AsyncSession]:
    async with db_engine.connect() as conn:
        trans = await conn.begin()
        session = AsyncSession(
            bind=conn,
            expire_on_commit=False,
            autoflush=False,
            join_transaction_mode="create_savepoint",
        )
        try:
            yield session
        finally:
            await session.close()
            if trans.is_active:
                await trans.rollback()


@pytest.fixture
def app(db_session: AsyncSession) -> FastAPI:
    from rh.core.db import get_session
    from rh.main import create_app

    application = create_app()

    async def _override_get_session() -> AsyncIterator[AsyncSession]:
        yield db_session

    application.dependency_overrides[get_session] = _override_get_session
    return application


@pytest.fixture
async def client(app: FastAPI) -> AsyncIterator[AsyncClient]:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
