"""Issuing, rotating and revoking token pairs (PLAN.md §9).

* Access token: JWT, ``ACCESS_TOKEN_EXPIRE_MINUTES`` (15), claims ``sub`` + ``roles`` +
  ``ver`` (the user's ``token_version``) + ``mfa: true`` when the session was opened with
  two-step login (required for every non-citizen account by ``get_current_user``).
  Not stored; ``get_current_user`` reloads the
  user (and roles) on every request, so role changes and deactivation take effect
  immediately, and :func:`invalidate_access_tokens` (password change, deactivation)
  makes every earlier access token fail with 401 ``INVALID_TOKEN``.
* Refresh token: JWT, ``REFRESH_TOKEN_EXPIRE_DAYS`` (7). Each one has a
  ``refresh_tokens`` row whose ``id`` is the token's ``jti``; only the id is stored,
  never the token. A refresh token is single use: refreshing revokes it
  (``revoked_at``) and links it to its successor (``replaced_by_id``). It carries the
  same ``mfa`` claim, so a refreshed session keeps (and never gains) the 2FA proof.

These helpers only add/flush; the calling service commits.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from fastapi import Request
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from rh.core.config import get_settings
from rh.core.errors import UnauthorizedError
from rh.core.security import TokenType, create_access_token, create_refresh_token, decode_token
from rh.modules.auth.models import RefreshToken
from rh.modules.users.models import User

_MAX_USER_AGENT = 512


@dataclass(frozen=True)
class TokenPair:
    access_token: str
    refresh_token: str
    expires_in: int  # access-token lifetime, seconds
    refresh_expires_in: int  # refresh-token lifetime, seconds
    refresh_token_id: uuid.UUID


def _client_meta(request: Request | None) -> tuple[str | None, str | None]:
    if request is None:
        return None, None
    ip = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    return (ip[:45] if ip else None), (user_agent[:_MAX_USER_AGENT] if user_agent else None)


async def issue_token_pair(
    session: AsyncSession, user: User, request: Request | None = None, *, mfa: bool = False
) -> TokenPair:
    """Create an access + refresh token for ``user`` and flush the refresh-token row.

    ``mfa=True`` only after a successful two-step-login code (``rh.modules.auth.mfa``).
    """
    settings = get_settings()
    access_delta = timedelta(minutes=settings.access_token_expire_minutes)
    refresh_delta = timedelta(days=settings.refresh_token_expire_days)
    mfa_claim = {"mfa": True} if mfa else {}

    access_token = create_access_token(
        user.id,
        {"roles": sorted(user.role_codes), "ver": user.token_version or 0, **mfa_claim},
        expires_delta=access_delta,
    )
    refresh_token = create_refresh_token(user.id, mfa_claim or None, expires_delta=refresh_delta)
    claims = decode_token(refresh_token, TokenType.REFRESH)
    token_id = uuid.UUID(claims["jti"])

    ip, user_agent = _client_meta(request)
    session.add(
        RefreshToken(
            id=token_id,
            user_id=user.id,
            expires_at=datetime.fromtimestamp(claims["exp"], tz=UTC),
            ip_address=ip,
            user_agent=user_agent,
        )
    )
    await session.flush()
    return TokenPair(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=int(access_delta.total_seconds()),
        refresh_expires_in=int(refresh_delta.total_seconds()),
        refresh_token_id=token_id,
    )


def refresh_token_id(claims: dict[str, object]) -> uuid.UUID:
    """The ``refresh_tokens.id`` of decoded refresh-token claims."""
    try:
        return uuid.UUID(str(claims["jti"]))
    except ValueError as exc:
        raise UnauthorizedError("Invalid token.", code="INVALID_TOKEN") from exc


async def get_refresh_token_for_update(
    session: AsyncSession, token_id: uuid.UUID
) -> RefreshToken | None:
    """Load a refresh-token row with ``FOR UPDATE`` so concurrent refreshes serialise."""
    return await session.scalar(
        select(RefreshToken)
        .where(RefreshToken.id == token_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )


async def revoke_all_refresh_tokens(session: AsyncSession, user_id: uuid.UUID) -> int:
    """Revoke every active refresh token of ``user_id``; returns how many were revoked."""
    result = await session.execute(
        update(RefreshToken)
        .where(RefreshToken.user_id == user_id, RefreshToken.revoked_at.is_(None))
        .values(revoked_at=datetime.now(UTC))
        .execution_options(synchronize_session=False)
    )
    return int(result.rowcount or 0)  # type: ignore[attr-defined]


def invalidate_access_tokens(user: User) -> None:
    """Make every access token issued to ``user`` so far invalid (no flush/commit)."""
    user.token_version = (user.token_version or 0) + 1
