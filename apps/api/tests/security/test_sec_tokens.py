"""RW-SEC-03 (access tokens outlive password change / deactivation) and RW-SEC-10
(JWT algorithm pinning), plus guard tests for token handling."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import jwt
import pytest
from httpx import AsyncClient
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from rh.core.config import Settings, get_settings
from rh.core.security import create_refresh_token
from rh.seed import seed_rbac
from tests.factories import auth_headers, create_user

PASSWORD = "correct horse battery"
NEW_PASSWORD = "another long passphrase"


@pytest.fixture(autouse=True)
async def _rbac(db_session: AsyncSession) -> None:
    await seed_rbac(db_session)


async def _login(client: AsyncClient, email: str, password: str = PASSWORD) -> dict:
    response = await client.post(
        "/api/v1/auth/login", json={"identifier": email, "password": password}
    )
    assert response.status_code == 200, response.text
    return response.json()


async def test_password_change_revokes_existing_access_tokens(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    """A stolen access token must not survive the victim changing their password."""
    await create_user(db_session, email="tv@example.com", password=PASSWORD)
    stolen = (await _login(client, "tv@example.com"))["access_token"]
    mine = (await _login(client, "tv@example.com"))["access_token"]

    response = await client.post(
        "/api/v1/users/me/password",
        headers={"Authorization": f"Bearer {mine}"},
        json={"current_password": PASSWORD, "new_password": NEW_PASSWORD},
    )
    assert response.status_code == 204, response.text

    response = await client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {stolen}"})
    assert response.status_code == 401, response.text
    assert response.json()["error"]["code"] == "INVALID_TOKEN"

    fresh = (await _login(client, "tv@example.com", NEW_PASSWORD))["access_token"]
    response = await client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {fresh}"})
    assert response.status_code == 200


async def test_reactivation_does_not_revive_old_access_tokens(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    admin = await create_user(db_session, roles=["administrator"])
    await create_user(db_session, email="react@example.com", password=PASSWORD)
    tokens = await _login(client, "react@example.com")
    user_id = tokens["user"]["id"]
    old = {"Authorization": f"Bearer {tokens['access_token']}"}

    for active in (False, True):
        response = await client.patch(
            f"/api/v1/users/{user_id}", headers=auth_headers(admin), json={"is_active": active}
        )
        assert response.status_code == 200, response.text

    response = await client.get("/api/v1/users/me", headers=old)
    assert response.status_code == 401, response.text


def _forge(claims: dict, *, key: str, algorithm: str) -> str:
    return jwt.encode(claims, key, algorithm=algorithm)


def _claims(sub: str, **extra: object) -> dict:
    now = datetime.now(UTC)
    settings = get_settings()
    return {
        "sub": sub,
        "type": "access",
        "iss": settings.jwt_issuer,
        "aud": settings.token_audience,
        "iat": now,
        "exp": now + timedelta(minutes=5),
        "jti": "a" * 32,
        **extra,
    }


@pytest.mark.filterwarnings("ignore::jwt.warnings.InsecureKeyLengthWarning")
async def test_alg_none_and_wrong_alg_tokens_are_rejected(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    user = await create_user(db_session)
    secret = get_settings().jwt_secret_key
    unsigned = jwt.encode(_claims(str(user.id)), None, algorithm="none")
    other_alg = _forge(_claims(str(user.id)), key=secret, algorithm="HS512")
    wrong_key = _forge(_claims(str(user.id)), key="x" * 48, algorithm="HS256")
    for token in (unsigned, other_alg, wrong_key):
        response = await client.get(
            "/api/v1/users/me", headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 401, token


async def test_refresh_token_is_not_an_access_token(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    user = await create_user(db_session)
    token = create_refresh_token(user.id)
    response = await client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 401


async def test_missing_required_claims_rejected(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    user = await create_user(db_session)
    secret = get_settings().jwt_secret_key
    # Control: the forged claims are otherwise valid.
    ok = _forge(_claims(str(user.id)), key=secret, algorithm="HS256")
    control = await client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {ok}"})
    assert control.status_code == 200
    for missing in ("exp", "type", "sub", "jti", "iat", "iss", "aud"):
        claims = _claims(str(user.id))
        claims.pop(missing)
        token = _forge(claims, key=secret, algorithm="HS256")
        response = await client.get(
            "/api/v1/users/me", headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 401, missing


async def test_tokens_from_another_issuer_or_environment_are_rejected(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    # D-09: a token minted by another environment (or service) with the same secret.
    user = await create_user(db_session)
    secret = get_settings().jwt_secret_key
    for override in (
        {"aud": "roadwatch:production"},
        {"aud": ["roadwatch:staging"]},
        {"iss": "someone-else"},
    ):
        token = _forge(_claims(str(user.id), **override), key=secret, algorithm="HS256")
        response = await client.get(
            "/api/v1/users/me", headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 401, override
        assert response.json()["error"]["code"] == "INVALID_TOKEN"


def test_audience_defaults_to_the_environment() -> None:
    assert Settings(environment="development").token_audience == "roadwatch:development"
    assert Settings(jwt_audience="custom").token_audience == "custom"
    token = create_refresh_token("x")
    claims = jwt.decode(token, options={"verify_signature": False})
    assert claims["iss"] == "roadwatch-api"
    assert claims["aud"] == get_settings().token_audience


def test_only_hmac_jwt_algorithms_are_configurable() -> None:
    for bad in ("none", "RS256", "ES256", "hs256 "):
        with pytest.raises(ValidationError):
            Settings(jwt_algorithm=bad)
    assert Settings(jwt_algorithm="HS512").jwt_algorithm == "HS512"
