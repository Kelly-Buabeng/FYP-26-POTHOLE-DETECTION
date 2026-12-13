"""User endpoints.

Self-service (any authenticated user):

* ``GET   /users/me``           - the current user.
* ``PATCH /users/me``           - change ``full_name`` (email/phone changes need a
  verification flow and are not supported yet: unknown fields -> 422).
* ``POST  /users/me/password``  - change password; revokes every refresh and access
  token, including the caller's (204).

Administration:

* ``GET  /users``                  - ``users:read_all``; filters role, is_active, search.
* ``GET  /users/{user_id}``        - ``users:read_all``.
* ``POST /users``                  - ``users:manage``; staff account + roles + membership.
* ``PATCH /users/{user_id}``       - ``users:manage``; ``full_name`` / ``is_active``.
* ``PUT  /users/{user_id}/roles``  - ``users:manage``; replace the role set.
* ``GET  /roles``                  - ``users:read_all``; roles with permission codes.

Error codes: ``NOT_AUTHENTICATED``/``INVALID_TOKEN``/``TOKEN_EXPIRED`` (401),
``ACCOUNT_DISABLED``/``INSUFFICIENT_PERMISSIONS`` (403), ``NOT_FOUND`` (404),
``EMAIL_TAKEN``/``PHONE_TAKEN``/``CANNOT_DEACTIVATE_SELF``/
``CANNOT_REMOVE_OWN_ADMIN_ROLE`` (409), ``VALIDATION_ERROR``/
``INVALID_CURRENT_PASSWORD``/``PASSWORD_UNCHANGED`` (422).
"""

from __future__ import annotations

import uuid
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Query, Request, status

from rh.core.db import SessionDep
from rh.core.schemas import ErrorResponse, Page, Pagination
from rh.modules.auth.dependencies import CurrentUser, require_permissions
from rh.modules.users import service
from rh.modules.users.models import User
from rh.modules.users.rbac import PermissionCode, RoleCode
from rh.modules.users.schemas import (
    PasswordChange,
    RoleOut,
    UserAdminUpdate,
    UserCreate,
    UserOut,
    UserRolesUpdate,
    UserSelfUpdate,
)

_AUTH_ERRORS: dict[int | str, dict[str, object]] = {
    401: {"model": ErrorResponse, "description": "Missing, invalid or expired access token."},
    403: {
        "model": ErrorResponse,
        "description": "`ACCOUNT_DISABLED` or `INSUFFICIENT_PERMISSIONS`.",
    },
}

router = APIRouter(prefix="/users", tags=["users"], responses=_AUTH_ERRORS)
roles_router = APIRouter(prefix="/roles", tags=["users"], responses=_AUTH_ERRORS)

UserReader = Annotated[User, Depends(require_permissions(PermissionCode.USERS_READ_ALL))]
UserManager = Annotated[User, Depends(require_permissions(PermissionCode.USERS_MANAGE))]

_NOT_FOUND: dict[int | str, dict[str, Any]] = {
    404: {"model": ErrorResponse, "description": "User not found."}
}
_CONFLICT: dict[int | str, dict[str, Any]] = {
    409: {"model": ErrorResponse, "description": "See the error codes above."}
}


# ----------------------------------------------------------------------------- self-service


@router.get("/me", response_model=UserOut, summary="Get the current user")
async def get_me(user: CurrentUser, session: SessionDep) -> UserOut:
    return await service.to_user_out(session, user)


@router.patch("/me", response_model=UserOut, summary="Update the current user")
async def update_me(body: UserSelfUpdate, user: CurrentUser, session: SessionDep) -> UserOut:
    """Only `full_name` can be changed for now."""
    user = await service.update_me(session, user, body)
    return await service.to_user_out(session, user)


@router.post(
    "/me/password",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Change the current user's password",
)
async def change_my_password(
    body: PasswordChange, user: CurrentUser, session: SessionDep, request: Request
) -> None:
    """Requires `current_password`. Signs out every device, including this one: all
    refresh tokens are revoked and every access token issued so far (also the one
    used for this request) is rejected with 401 `INVALID_TOKEN`. Sign in again with
    the new password.

    422 `INVALID_CURRENT_PASSWORD` (also for OTP-only accounts without a password),
    422 `PASSWORD_UNCHANGED`.
    """
    await service.change_password(session, user, body, request)


# ----------------------------------------------------------------------------- administration


@router.get("", response_model=Page[UserOut], summary="List users")
async def list_users(
    _: UserReader,
    session: SessionDep,
    pagination: Pagination,
    role: Annotated[RoleCode | None, Query(description="Only users with this role.")] = None,
    is_active: Annotated[bool | None, Query(description="Filter by active flag.")] = None,
    search: Annotated[
        str | None,
        Query(min_length=1, max_length=100, description="Substring of name, email or phone."),
    ] = None,
) -> Page[UserOut]:
    users, total = await service.list_users(
        session,
        offset=pagination.offset,
        limit=pagination.limit,
        role=role,
        is_active=is_active,
        search=search.strip() if search else None,
    )
    items = await service.to_user_outs(session, users)
    return Page[UserOut].create(items, total=total, params=pagination)


@router.post(
    "",
    response_model=UserOut,
    status_code=status.HTTP_201_CREATED,
    summary="Create a staff user",
    responses=_CONFLICT,
)
async def create_user(
    body: UserCreate, actor: UserManager, session: SessionDep, request: Request
) -> UserOut:
    """Creates an account with the given roles and optional agency membership.
    409 `EMAIL_TAKEN` / `PHONE_TAKEN`; 422 for an unknown agency or a team that does
    not belong to the agency."""
    user = await service.create_user(session, actor, body, request)
    return await service.to_user_out(session, user)


@router.get("/{user_id}", response_model=UserOut, summary="Get a user", responses=_NOT_FOUND)
async def get_user(user_id: uuid.UUID, _: UserReader, session: SessionDep) -> UserOut:
    user = await service.get_user(session, user_id)
    return await service.to_user_out(session, user)


@router.patch(
    "/{user_id}",
    response_model=UserOut,
    summary="Update a user (name, active flag)",
    responses={**_NOT_FOUND, **_CONFLICT},
)
async def update_user(
    user_id: uuid.UUID,
    body: UserAdminUpdate,
    actor: UserManager,
    session: SessionDep,
    request: Request,
) -> UserOut:
    """Deactivating a user revokes their refresh tokens and blocks their access tokens
    immediately (403 `ACCOUNT_DISABLED`); those tokens stay invalid if the account is
    re-activated. 409 `CANNOT_DEACTIVATE_SELF`."""
    user = await service.admin_update_user(session, actor, user_id, body, request)
    return await service.to_user_out(session, user)


@router.put(
    "/{user_id}/roles",
    response_model=UserOut,
    summary="Replace a user's roles",
    responses={**_NOT_FOUND, **_CONFLICT},
)
async def replace_user_roles(
    user_id: uuid.UUID,
    body: UserRolesUpdate,
    actor: UserManager,
    session: SessionDep,
    request: Request,
) -> UserOut:
    """Sets the complete role set (takes effect on the user's next request).
    409 `CANNOT_REMOVE_OWN_ADMIN_ROLE`."""
    user = await service.replace_roles(session, actor, user_id, body.roles, request)
    return await service.to_user_out(session, user)


@roles_router.get("", response_model=list[RoleOut], summary="List roles and their permissions")
async def list_roles(_: UserReader, session: SessionDep) -> list[RoleOut]:
    return await service.list_roles(session)
