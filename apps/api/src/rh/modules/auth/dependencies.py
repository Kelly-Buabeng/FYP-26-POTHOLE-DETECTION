"""Authentication / authorisation dependencies shared by every module.

Usage::

    from rh.modules.auth.dependencies import CurrentUser, OptionalUser, require_permissions
    from rh.modules.users.rbac import PermissionCode, RoleCode

    @router.get("/me")
    async def me(user: CurrentUser) -> UserOut: ...

    @router.post("", dependencies=[Depends(require_permissions(PermissionCode.REPORTS_CREATE))])
    async def create_report(...): ...

    @router.get("/admin-only")
    async def admin_only(user: Annotated[User, Depends(require_roles(RoleCode.ADMINISTRATOR))]):
        ...

Errors (standard envelope):

* 401 ``NOT_AUTHENTICATED`` - no ``Authorization: Bearer`` header.
* 401 ``INVALID_TOKEN`` / ``TOKEN_EXPIRED`` - from ``decode_token`` (also for an
  unknown user id in ``sub``, or a token revoked by a password change / deactivation:
  its ``ver`` claim differs from ``users.token_version``).
* 401 ``MFA_REQUIRED`` - a staff account (any role but ``citizen``) whose session did
  not pass two-step login.
* 403 ``ACCOUNT_DISABLED`` - the user exists but ``is_active`` is false.
* 403 ``INSUFFICIENT_PERMISSIONS`` - from ``require_roles`` / ``require_permissions``.
"""

from __future__ import annotations

import uuid
from collections.abc import Awaitable, Callable
from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from rh.core.db import SessionDep
from rh.core.errors import ForbiddenError, UnauthorizedError
from rh.core.security import TokenType, decode_token
from rh.modules.users.models import Role, User

bearer_scheme = HTTPBearer(
    auto_error=False,
    description="Access token from the auth endpoints: `Authorization: Bearer <token>`.",
)

BearerCredentials = Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)]


async def load_user_from_token(session: AsyncSession, token: str) -> User:
    """Validate an access token and return its active user (roles + permissions loaded)."""
    claims = decode_token(token, TokenType.ACCESS)
    try:
        user_id = uuid.UUID(str(claims["sub"]))
    except ValueError as exc:
        raise UnauthorizedError("Invalid token.", code="INVALID_TOKEN") from exc

    user = await session.scalar(
        select(User)
        .where(User.id == user_id)
        .options(selectinload(User.roles).selectinload(Role.permissions))
    )
    if user is None:
        raise UnauthorizedError("Invalid token.", code="INVALID_TOKEN")
    if not user.is_active:
        raise ForbiddenError("This account has been disabled.", code="ACCOUNT_DISABLED")
    # Tokens issued before a password change / deactivation carry an older version.
    # (Tokens without the claim predate token versions and count as version 0.)
    if claims.get("ver", 0) != user.token_version:
        raise UnauthorizedError("Token has been revoked.", code="INVALID_TOKEN")
    # Staff sessions must have passed two-step login (PLAN.md §9). This also covers a
    # citizen promoted to staff while signed in, and tokens issued before 2FA existed.
    if user.requires_mfa and claims.get("mfa") is not True:
        raise UnauthorizedError("Sign in again with two-step verification.", code="MFA_REQUIRED")
    return user


async def get_optional_user(session: SessionDep, credentials: BearerCredentials) -> User | None:
    """The authenticated user, or ``None`` when no bearer token was sent.

    A token that *is* sent but invalid/expired still raises 401.
    """
    if credentials is None:
        return None
    return await load_user_from_token(session, credentials.credentials)


async def get_current_user(session: SessionDep, credentials: BearerCredentials) -> User:
    """The authenticated, active user; 401 ``NOT_AUTHENTICATED`` without a token."""
    if credentials is None:
        raise UnauthorizedError("Not authenticated.", code="NOT_AUTHENTICATED")
    return await load_user_from_token(session, credentials.credentials)


CurrentUser = Annotated[User, Depends(get_current_user)]
OptionalUser = Annotated[User | None, Depends(get_optional_user)]


def require_roles(*codes: str) -> Callable[[User], Awaitable[User]]:
    """Dependency factory: the user must have **at least one** of ``codes``."""
    if not codes:
        raise ValueError("require_roles() needs at least one role code")
    wanted = frozenset(str(code) for code in codes)

    async def _require_roles(user: CurrentUser) -> User:
        if user.role_codes.isdisjoint(wanted):
            raise ForbiddenError(
                "You do not have the role required for this action.",
                code="INSUFFICIENT_PERMISSIONS",
            )
        return user

    return _require_roles


def require_permissions(*codes: str) -> Callable[[User], Awaitable[User]]:
    """Dependency factory: the user must have **every one** of ``codes``."""
    if not codes:
        raise ValueError("require_permissions() needs at least one permission code")
    wanted = frozenset(str(code) for code in codes)

    async def _require_permissions(user: CurrentUser) -> User:
        if not wanted <= user.permission_codes:
            raise ForbiddenError(
                "You do not have permission to perform this action.",
                code="INSUFFICIENT_PERMISSIONS",
            )
        return user

    return _require_permissions
