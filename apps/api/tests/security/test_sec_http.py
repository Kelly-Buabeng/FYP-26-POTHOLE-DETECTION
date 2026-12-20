"""RW-SEC-04 (request body size), RW-SEC-06 (security headers), RW-SEC-07 (API docs in
production) and RW-SEC-08 (CORS)."""

from __future__ import annotations

from collections.abc import AsyncIterator

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from pydantic import ValidationError

from rh.core.config import Settings, get_settings

STRONG_SECRET = "s" * 48


def _production_settings(**overrides: object) -> Settings:
    values: dict[str, object] = {
        "environment": "production",
        "jwt_secret_key": STRONG_SECRET,
        "data_encryption_key": "d" * 40,
        "database_url": get_settings().database_url,
        "cors_origins": "https://dashboard.roadwatch.example",
        "public_base_url": "https://api.roadwatch.example",
    }
    values.update(overrides)
    return Settings(**values)  # type: ignore[arg-type]


async def _client_for(app: FastAPI) -> AsyncClient:
    return AsyncClient(transport=ASGITransport(app=app), base_url="http://test")


@pytest.fixture
async def prod_client() -> AsyncIterator[AsyncClient]:
    from rh.main import create_app

    app = create_app(_production_settings())
    async with await _client_for(app) as client:
        yield client


# ----------------------------------------------------------------------------- body size


async def test_oversized_json_body_is_rejected_with_413(client: AsyncClient) -> None:
    body = b'{"identifier": "' + b"a" * 2_000_000 + b'", "password": "x"}'
    response = await client.post(
        "/api/v1/auth/login", content=body, headers={"Content-Type": "application/json"}
    )
    assert response.status_code == 413, response.text[:200]
    assert response.json()["error"]["code"] == "PAYLOAD_TOO_LARGE"


async def test_oversized_chunked_body_without_content_length_is_rejected(
    client: AsyncClient,
) -> None:
    async def chunks() -> AsyncIterator[bytes]:
        yield b'{"identifier": "'
        for _ in range(40):
            yield b"a" * 65_536
        yield b'", "password": "x"}'

    response = await client.post(
        "/api/v1/auth/login", content=chunks(), headers={"Content-Type": "application/json"}
    )
    assert "content-length" not in {k.lower() for k in response.request.headers}
    assert response.status_code == 413, response.text[:200]


async def test_normal_bodies_still_work(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/auth/login", json={"identifier": "nobody@example.com", "password": "x" * 12}
    )
    assert response.status_code == 401


# ----------------------------------------------------------------------------- headers


async def test_security_headers_on_api_responses(client: AsyncClient) -> None:
    for path in ("/api/v1/health", "/api/v1/does-not-exist", "/health"):
        response = await client.get(path)
        assert response.headers["X-Content-Type-Options"] == "nosniff", path
        assert response.headers["X-Frame-Options"] == "DENY", path
        assert response.headers["Referrer-Policy"] == "no-referrer", path
        assert "frame-ancestors 'none'" in response.headers["Content-Security-Policy"], path
    # Not in production: no HSTS (local http development).
    assert "Strict-Transport-Security" not in response.headers


async def test_api_responses_are_not_cached(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/auth/login", json={"identifier": "nobody@example.com", "password": "x" * 12}
    )
    assert response.headers["Cache-Control"] == "no-store"
    response = await client.get("/api/v1/report-categories")
    assert response.headers["Cache-Control"] == "no-store"


async def test_hsts_in_production(prod_client: AsyncClient) -> None:
    response = await prod_client.get("/health")
    assert response.headers["Strict-Transport-Security"].startswith("max-age=31536000")


async def test_docs_still_render_in_development(client: AsyncClient) -> None:
    response = await client.get("/docs")
    assert response.status_code == 200
    # The strict API CSP would break Swagger UI; it is only applied to API responses.
    assert "default-src 'none'" not in response.headers.get("Content-Security-Policy", "")


# ----------------------------------------------------------------------------- docs


async def test_api_docs_disabled_in_production(prod_client: AsyncClient) -> None:
    for path in ("/docs", "/redoc", "/api/v1/openapi.json"):
        response = await prod_client.get(path)
        assert response.status_code == 404, path


def test_api_docs_setting_defaults() -> None:
    assert Settings(enable_api_docs="").api_docs_enabled is True  # empty .env value
    assert _production_settings().api_docs_enabled is False
    assert Settings(enable_api_docs="false").api_docs_enabled is False


async def test_api_docs_can_be_enabled_in_production() -> None:
    from rh.main import create_app

    app = create_app(_production_settings(enable_api_docs=True))
    async with await _client_for(app) as client:
        assert (await client.get("/api/v1/openapi.json")).status_code == 200


# ----------------------------------------------------------------------------- CORS


def test_production_refuses_wildcard_cors() -> None:
    with pytest.raises(ValidationError):
        _production_settings(cors_origins="*")


async def test_cors_does_not_allow_credentials(client: AsyncClient) -> None:
    """Auth uses bearer tokens, never cookies: credentialed CORS is not needed."""
    response = await client.options(
        "/api/v1/users/me",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "authorization",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:3000"
    assert "access-control-allow-credentials" not in response.headers


async def test_cors_rejects_unknown_origin(client: AsyncClient) -> None:
    response = await client.options(
        "/api/v1/users/me",
        headers={"Origin": "https://evil.example", "Access-Control-Request-Method": "GET"},
    )
    assert "access-control-allow-origin" not in response.headers


# ----------------------------------------------------------------------------- hosts


async def test_trusted_hosts_rejects_unknown_host() -> None:
    from rh.main import create_app

    app = create_app(_production_settings(trusted_hosts="api.roadwatch.example"))
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://api.roadwatch.example"
    ) as client:
        assert (await client.get("/health")).status_code == 200
        response = await client.get("/health", headers={"Host": "evil.example"})
        assert response.status_code == 400
