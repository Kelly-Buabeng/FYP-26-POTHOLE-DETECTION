from __future__ import annotations

from datetime import timedelta

import pytest

from rh.core.config import INSECURE_DEFAULT_JWT_SECRET, Settings
from rh.core.errors import UnauthorizedError
from rh.core.security import (
    TokenType,
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)


def test_hash_and_verify_password() -> None:
    hashed = hash_password("correct horse battery staple")
    assert hashed != "correct horse battery staple"
    assert hashed.startswith("$argon2")
    assert verify_password("correct horse battery staple", hashed)
    assert not verify_password("wrong", hashed)
    assert not verify_password("anything", "not-a-hash")


def test_access_token_round_trip() -> None:
    token = create_access_token("user-1", {"roles": ["citizen"]})
    claims = decode_token(token, TokenType.ACCESS)
    assert claims["sub"] == "user-1"
    assert claims["type"] == "access"
    assert claims["roles"] == ["citizen"]
    assert {"iat", "exp", "jti"} <= claims.keys()
    assert claims["exp"] - claims["iat"] == 15 * 60


def test_refresh_token_round_trip() -> None:
    claims = decode_token(create_refresh_token("user-1"), "refresh")
    assert claims["sub"] == "user-1"
    assert claims["type"] == "refresh"
    assert claims["exp"] - claims["iat"] == 7 * 24 * 3600


def test_tokens_have_unique_jti() -> None:
    a = decode_token(create_refresh_token("u"), TokenType.REFRESH)
    b = decode_token(create_refresh_token("u"), TokenType.REFRESH)
    assert a["jti"] != b["jti"]


def test_wrong_token_type_rejected() -> None:
    with pytest.raises(UnauthorizedError) as exc_info:
        decode_token(create_refresh_token("user-1"), TokenType.ACCESS)
    assert exc_info.value.code == "INVALID_TOKEN"
    assert exc_info.value.status_code == 401


def test_expired_token_rejected() -> None:
    token = create_access_token("user-1", expires_delta=timedelta(seconds=-1))
    with pytest.raises(UnauthorizedError) as exc_info:
        decode_token(token, TokenType.ACCESS)
    assert exc_info.value.code == "TOKEN_EXPIRED"


def test_tampered_token_rejected() -> None:
    other = Settings(jwt_secret_key="another-secret-that-is-long-enough-123")
    token = create_access_token("user-1", settings=other)
    with pytest.raises(UnauthorizedError) as exc_info:
        decode_token(token, TokenType.ACCESS)
    assert exc_info.value.code == "INVALID_TOKEN"


def test_reserved_claims_cannot_be_overridden() -> None:
    with pytest.raises(ValueError, match="reserved"):
        create_access_token("user-1", {"sub": "someone-else"})


def test_production_rejects_insecure_secret() -> None:
    with pytest.raises(ValueError, match="JWT_SECRET_KEY"):
        Settings(
            environment="production",
            jwt_secret_key=INSECURE_DEFAULT_JWT_SECRET,
            data_encryption_key="d" * 40,
        )
    Settings(environment="production", jwt_secret_key="x" * 40, data_encryption_key="d" * 40)


def test_production_requires_a_separate_data_encryption_key() -> None:
    for bad in ("", "short", "x" * 40):  # missing, weak, or the JWT key itself
        with pytest.raises(ValueError, match="DATA_ENCRYPTION_KEY"):
            Settings(environment="production", jwt_secret_key="x" * 40, data_encryption_key=bad)
