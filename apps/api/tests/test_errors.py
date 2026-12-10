from __future__ import annotations

from collections.abc import AsyncIterator

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from pydantic import Field

from rh.core.errors import ConflictError, NotFoundError
from rh.core.schemas import Page, Pagination, RequestModel


class _ItemIn(RequestModel):
    name: str = Field(min_length=1, max_length=10)
    quantity: int = Field(ge=1)


@pytest.fixture
def test_app(app: FastAPI) -> FastAPI:
    """The real app plus a few test-only routes (never registered in production)."""

    @app.post("/_test/items", status_code=201)
    async def create_item(item: _ItemIn) -> dict[str, object]:
        return item.model_dump()

    @app.get("/_test/missing")
    async def missing() -> None:
        raise NotFoundError("Item not found")

    @app.get("/_test/conflict")
    async def conflict() -> None:
        raise ConflictError("Already exists", code="ITEM_EXISTS", details=[{"field": "name"}])

    @app.get("/_test/boom")
    async def boom() -> None:
        raise RuntimeError("secret internal detail")

    @app.get("/_test/page", response_model=Page[int])
    async def page(pagination: Pagination) -> Page[int]:
        return Page[int].create([1, 2], total=2, params=pagination)

    return app


@pytest.fixture
async def test_client(test_app: FastAPI) -> AsyncIterator[AsyncClient]:
    transport = ASGITransport(app=test_app, raise_app_exceptions=False)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


def _assert_envelope(body: dict, code: str) -> dict:
    assert set(body) == {"error"}
    error = body["error"]
    assert set(error) == {"code", "message", "details", "request_id"}
    assert error["code"] == code
    assert isinstance(error["message"], str) and error["message"]
    return error


async def test_request_id_generated(client: AsyncClient) -> None:
    response = await client.get("/api/v1/health")
    assert response.headers["x-request-id"]


async def test_request_id_echoed(client: AsyncClient) -> None:
    response = await client.get("/api/v1/health", headers={"X-Request-ID": "abc-123"})
    assert response.headers["x-request-id"] == "abc-123"


async def test_malformed_request_id_replaced(client: AsyncClient) -> None:
    response = await client.get("/api/v1/health", headers={"X-Request-ID": "bad id<script>"})
    assert response.headers["x-request-id"] != "bad id<script>"


async def test_unknown_route_404_format(client: AsyncClient) -> None:
    response = await client.get("/api/v1/does-not-exist", headers={"X-Request-ID": "req-404"})
    assert response.status_code == 404
    error = _assert_envelope(response.json(), "NOT_FOUND")
    assert error["details"] is None
    assert error["request_id"] == "req-404"


async def test_method_not_allowed_format(client: AsyncClient) -> None:
    response = await client.delete("/api/v1/health")
    assert response.status_code == 405
    _assert_envelope(response.json(), "METHOD_NOT_ALLOWED")


async def test_validation_error_format(test_client: AsyncClient) -> None:
    response = await test_client.post("/_test/items", json={"name": "x" * 11, "extra": 1})
    assert response.status_code == 422
    error = _assert_envelope(response.json(), "VALIDATION_ERROR")
    fields = {d["field"] for d in error["details"]}
    assert fields == {"body.name", "body.quantity", "body.extra"}
    assert all(d["message"] for d in error["details"])


async def test_valid_request_passes(test_client: AsyncClient) -> None:
    response = await test_client.post("/_test/items", json={"name": "  cone ", "quantity": 2})
    assert response.status_code == 201
    assert response.json() == {"name": "cone", "quantity": 2}


async def test_app_error_format(test_client: AsyncClient) -> None:
    response = await test_client.get("/_test/missing")
    assert response.status_code == 404
    assert _assert_envelope(response.json(), "NOT_FOUND")["message"] == "Item not found"

    response = await test_client.get("/_test/conflict")
    assert response.status_code == 409
    error = _assert_envelope(response.json(), "ITEM_EXISTS")
    assert error["details"] == [{"field": "name"}]


async def test_unhandled_error_does_not_leak(test_client: AsyncClient) -> None:
    response = await test_client.get("/_test/boom")
    assert response.status_code == 500
    error = _assert_envelope(response.json(), "INTERNAL_ERROR")
    assert "secret" not in response.text
    assert error["request_id"] == response.headers["x-request-id"]


async def test_pagination(test_client: AsyncClient) -> None:
    response = await test_client.get("/_test/page?page=2&page_size=5")
    assert response.json() == {"items": [1, 2], "total": 2, "page": 2, "page_size": 5}

    response = await test_client.get("/_test/page?page_size=101")
    assert response.status_code == 422
    error = _assert_envelope(response.json(), "VALIDATION_ERROR")
    assert error["details"][0]["field"] == "query.page_size"
