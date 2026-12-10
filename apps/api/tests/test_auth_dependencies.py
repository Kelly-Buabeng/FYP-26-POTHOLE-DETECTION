"""get_current_user / get_optional_user / require_roles / require_permissions."""

from __future__ import annotations

import uuid
from datetime import timedelta
from typing import Annotated

import pytest
from fastapi import APIRouter, Depends, FastAPI
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from rh.core.security import create_access_token, create_refresh_token
from rh.modules.auth.dependencies import (
    CurrentUser,
    OptionalUser,
    require_permissions,
    require_roles,
)
from rh.modules.users.models import User
from rh.modules.users.rbac import PermissionCode, RoleCode
from tests.factories import auth_headers, create_user

router = APIRouter(prefix="/_test-auth")


@router.get("/me")
async def me(user: CurrentUser) -> dict[str, object]:
    return {"id": str(user.id), "roles": sorted(user.role_codes)}


@router.get("/maybe")
async def maybe(user: OptionalUser) -> dict[str, object]:
    return {"id": str(user.id) if user else None}


@router.get("/staff")
async def staff(
    user: Annotated[User, Depends(require_roles(RoleCode.AUTHORITY_OFFICER, RoleCode.SUPERVISOR))],
) -> dict[str, object]:
    return {"id": str(user.id)}


@router.get(
    "/assign",
    dependencies=[
        Depends(
            require_permissions(PermissionCode.REPORTS_ASSIGN, PermissionCode.REPORTS_READ_AGENCY)
        )
    ],
)
async def assign() -> dict[str, object]:
    return {"ok": True}


@pytest.fixture
def app(app: FastAPI) -> FastAPI:
    app.include_router(router, prefix="/api/v1")
    return app


def _bearer(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


async def test_current_user_ok(client: AsyncClient, db_session: AsyncSession) -> None:
    user = await create_user(db_session, roles=["citizen"])
    response = await client.get("/api/v1/_test-auth/me", headers=auth_headers(user))
    assert response.status_code == 200
    assert response.json() == {"id": str(user.id), "roles": ["citizen"]}


async def test_missing_token_is_401(client: AsyncClient) -> None:
    response = await client.get("/api/v1/_test-auth/me")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "NOT_AUTHENTICATED"
    assert response.headers["www-authenticate"] == "Bearer"


async def test_garbage_token_is_401(client: AsyncClient) -> None:
    response = await client.get("/api/v1/_test-auth/me", headers=_bearer("not-a-jwt"))
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "INVALID_TOKEN"


async def test_expired_token_is_401(client: AsyncClient, db_session: AsyncSession) -> None:
    user = await create_user(db_session)
    token = create_access_token(user.id, expires_delta=timedelta(seconds=-10))
    response = await client.get("/api/v1/_test-auth/me", headers=_bearer(token))
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "TOKEN_EXPIRED"


async def test_refresh_token_rejected_as_access(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    user = await create_user(db_session)
    response = await client.get(
        "/api/v1/_test-auth/me", headers=_bearer(create_refresh_token(user.id))
    )
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "INVALID_TOKEN"


async def test_unknown_user_is_401(client: AsyncClient) -> None:
    response = await client.get(
        "/api/v1/_test-auth/me", headers=_bearer(create_access_token(uuid.uuid4()))
    )
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "INVALID_TOKEN"


async def test_non_uuid_subject_is_401(client: AsyncClient) -> None:
    response = await client.get(
        "/api/v1/_test-auth/me", headers=_bearer(create_access_token("not-a-uuid"))
    )
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "INVALID_TOKEN"


async def test_disabled_account_is_403(client: AsyncClient, db_session: AsyncSession) -> None:
    user = await create_user(db_session, is_active=False)
    response = await client.get("/api/v1/_test-auth/me", headers=auth_headers(user))
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "ACCOUNT_DISABLED"


async def test_optional_user(client: AsyncClient, db_session: AsyncSession) -> None:
    anonymous = await client.get("/api/v1/_test-auth/maybe")
    assert anonymous.status_code == 200
    assert anonymous.json() == {"id": None}

    user = await create_user(db_session)
    known = await client.get("/api/v1/_test-auth/maybe", headers=auth_headers(user))
    assert known.json() == {"id": str(user.id)}

    bad = await client.get("/api/v1/_test-auth/maybe", headers=_bearer("not-a-jwt"))
    assert bad.status_code == 401


@pytest.mark.parametrize(
    ("roles", "expected"),
    [
        (["citizen"], 403),
        (["authority_officer"], 200),
        (["supervisor"], 200),
        (["citizen", "supervisor"], 200),
    ],
)
async def test_require_roles(
    client: AsyncClient, db_session: AsyncSession, roles: list[str], expected: int
) -> None:
    user = await create_user(db_session, roles=roles)
    response = await client.get("/api/v1/_test-auth/staff", headers=auth_headers(user))
    assert response.status_code == expected
    if expected == 403:
        assert response.json()["error"]["code"] == "INSUFFICIENT_PERMISSIONS"


@pytest.mark.parametrize(
    ("roles", "expected"),
    [
        (["citizen"], 403),
        (["authority_officer"], 403),  # has read_agency but not assign
        (["supervisor"], 200),
        (["administrator"], 200),
    ],
)
async def test_require_permissions(
    client: AsyncClient, db_session: AsyncSession, roles: list[str], expected: int
) -> None:
    user = await create_user(db_session, roles=roles)
    response = await client.get("/api/v1/_test-auth/assign", headers=auth_headers(user))
    assert response.status_code == expected
    if expected == 403:
        assert response.json()["error"]["code"] == "INSUFFICIENT_PERMISSIONS"


async def test_require_permissions_without_token_is_401(client: AsyncClient) -> None:
    response = await client.get("/api/v1/_test-auth/assign")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "NOT_AUTHENTICATED"


def test_factories_need_codes() -> None:
    with pytest.raises(ValueError):
        require_roles()
    with pytest.raises(ValueError):
        require_permissions()
