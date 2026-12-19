"""D-02: shared Redis rate-limit backend (``RATE_LIMIT_BACKEND=redis``).

Runs against a real Redis: ``REDIS_TEST_URL`` if set (CI), otherwise a throw-away
``redis-server`` started on a free local port. Skipped when neither is available.
"""

from __future__ import annotations

import asyncio
import os
import shutil
import socket
import subprocess
import time
from collections.abc import AsyncIterator, Iterator

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from rh.core.config import Settings, get_settings
from rh.core.errors import ServiceUnavailableError
from rh.core.ratelimit import (
    InMemoryRateLimiter,
    Rate,
    RedisRateLimiter,
    build_rate_limiter,
)
from rh.seed import seed_rbac
from tests.factories import create_user

PASSWORD = "correct horse battery"


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


@pytest.fixture(scope="module")
def redis_url() -> Iterator[str]:
    if url := os.environ.get("REDIS_TEST_URL"):
        yield url
        return
    binary = shutil.which("redis-server")
    if binary is None:
        pytest.skip("redis-server not installed and REDIS_TEST_URL not set")
    port = _free_port()
    proc = subprocess.Popen(  # noqa: S603 - fixed arguments, local test server
        [binary, "--port", str(port), "--bind", "127.0.0.1", "--save", "", "--appendonly", "no"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        try:
            socket.create_connection(("127.0.0.1", port), timeout=0.2).close()
            break
        except OSError:
            time.sleep(0.05)
    else:  # pragma: no cover
        proc.kill()
        pytest.skip("redis-server did not start")
    try:
        yield f"redis://127.0.0.1:{port}/15"
    finally:
        proc.terminate()
        proc.wait(timeout=10)


@pytest.fixture
async def limiter(redis_url: str) -> AsyncIterator[RedisRateLimiter]:
    client = Redis.from_url(redis_url)
    await client.flushdb()
    rl = RedisRateLimiter(client)
    yield rl
    await rl.close()


def _settings(redis_url: str, **overrides: object) -> Settings:
    return get_settings().model_copy(
        update={"rate_limit_backend": "redis", "redis_url": redis_url, **overrides}
    )


# ----------------------------------------------------------------------------- backend


async def test_hit_peek_reset(limiter: RedisRateLimiter) -> None:
    rate = Rate(limit=2, window_seconds=60)
    assert await limiter.peek("k", rate) is None
    assert await limiter.hit("k", rate) is None
    assert await limiter.hit("k", rate) is None
    retry = await limiter.hit("k", rate)
    assert retry is not None and 59 < retry <= 60
    assert await limiter.peek("k", rate) is not None
    assert await limiter.hit("other", rate) is None  # keys are independent
    await limiter.reset("k")
    assert await limiter.hit("k", rate) is None


async def test_peek_does_not_consume(limiter: RedisRateLimiter) -> None:
    rate = Rate(limit=1, window_seconds=60)
    for _ in range(5):
        assert await limiter.peek("k", rate) is None
    assert await limiter.hit("k", rate) is None
    assert await limiter.hit("k", rate) is not None


async def test_window_slides(limiter: RedisRateLimiter) -> None:
    rate = Rate(limit=1, window_seconds=1)
    assert await limiter.hit("k", rate) is None
    retry = await limiter.hit("k", rate)
    assert retry is not None and retry <= 1
    await asyncio.sleep(1.1)
    assert await limiter.hit("k", rate) is None


async def test_keys_expire_with_their_window(limiter: RedisRateLimiter) -> None:
    await limiter.hit("k", Rate(limit=5, window_seconds=30))
    ttl = await limiter._client.pttl("rl:k")
    assert 0 < ttl <= 30_000


async def test_counts_are_shared_between_processes(redis_url: str) -> None:
    # Two clients stand in for two API workers: the limit holds across both.
    a, b = (RedisRateLimiter(Redis.from_url(redis_url)) for _ in range(2))
    await a._client.flushdb()
    rate = Rate(limit=3, window_seconds=60)
    results = [await a.hit("k", rate), await b.hit("k", rate), await a.hit("k", rate)]
    assert results == [None, None, None]
    assert await b.hit("k", rate) is not None
    await a.close()
    await b.close()


async def test_concurrent_hits_never_exceed_the_limit(limiter: RedisRateLimiter) -> None:
    rate = Rate(limit=10, window_seconds=60)
    results = await asyncio.gather(*(limiter.hit("burst", rate) for _ in range(60)))
    assert sum(r is None for r in results) == 10


async def test_matches_in_memory_semantics(limiter: RedisRateLimiter) -> None:
    rate = Rate(limit=3, window_seconds=60)
    memory = InMemoryRateLimiter()
    for _ in range(5):
        assert ((await limiter.hit("k", rate)) is None) == ((await memory.hit("k", rate)) is None)


async def test_unreachable_redis_fails_closed() -> None:
    client = Redis.from_url(
        f"redis://127.0.0.1:{_free_port()}/0", socket_connect_timeout=0.2, socket_timeout=0.2
    )
    rl = RedisRateLimiter(client)
    with pytest.raises(ServiceUnavailableError) as exc_info:
        await rl.hit("k", Rate(limit=1, window_seconds=60))
    assert exc_info.value.code == "RATE_LIMITER_UNAVAILABLE"
    with pytest.raises(ServiceUnavailableError):
        await rl.peek("k", Rate(limit=1, window_seconds=60))
    await rl.close()


def test_backend_selection(redis_url: str) -> None:
    assert isinstance(build_rate_limiter(get_settings()), InMemoryRateLimiter)
    assert isinstance(build_rate_limiter(_settings(redis_url)), RedisRateLimiter)
    with pytest.raises(ValueError):
        Settings(rate_limit_backend="memcached")  # type: ignore[arg-type]


# ----------------------------------------------------------------------------- through the API


async def _app_client(settings: Settings, db_session: AsyncSession) -> tuple[FastAPI, AsyncClient]:
    from rh.core.db import get_session
    from rh.main import create_app

    app = create_app(settings)

    async def _session() -> AsyncIterator[AsyncSession]:
        yield db_session

    app.dependency_overrides[get_session] = _session
    app.dependency_overrides[get_settings] = lambda: settings
    return app, AsyncClient(transport=ASGITransport(app=app), base_url="http://test")


async def test_login_limit_through_redis(redis_url: str, db_session: AsyncSession) -> None:
    await seed_rbac(db_session)
    await create_user(db_session, email="ama@example.com", password=PASSWORD)
    settings = _settings(redis_url, rate_limit_login_ip="2/300")
    flush = Redis.from_url(redis_url)
    await flush.flushdb()
    await flush.aclose()
    app, client = await _app_client(settings, db_session)
    async with client:
        body = {"identifier": "ama@example.com", "password": PASSWORD}
        codes = [(await client.post("/api/v1/auth/login", json=body)).status_code for _ in range(3)]
        assert codes == [200, 200, 429]
        ready = await client.get("/api/v1/health/ready")
        assert ready.status_code == 200
        assert ready.json()["checks"]["rate_limiter"] == "ok"
    assert isinstance(app.state.rate_limiter, RedisRateLimiter)
    await app.state.rate_limiter.close()


async def test_api_fails_closed_when_redis_is_down(db_session: AsyncSession) -> None:
    await seed_rbac(db_session)
    down = f"redis://127.0.0.1:{_free_port()}/0"
    settings = _settings(down, redis_timeout_seconds=0.2)
    app, client = await _app_client(settings, db_session)
    async with client:
        login = await client.post(
            "/api/v1/auth/login", json={"identifier": "x@example.com", "password": PASSWORD}
        )
        assert login.status_code == 503
        assert login.json()["error"]["code"] == "RATE_LIMITER_UNAVAILABLE"
        ready = await client.get("/api/v1/health/ready")
        assert ready.status_code == 503
        # Endpoints without rate limits keep working.
        assert (await client.get("/health")).status_code == 200
    await app.state.rate_limiter.close()


async def test_memory_backend_readiness(client: AsyncClient) -> None:
    ready = await client.get("/api/v1/health/ready")
    assert ready.json()["checks"]["rate_limiter"] == "in-process"
