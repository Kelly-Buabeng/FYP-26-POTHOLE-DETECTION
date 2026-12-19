"""User and role schemas.

No schema here (or anywhere) exposes ``password_hash``, token ids or OTP hashes.
"""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import Field, field_validator

from rh.core.schemas import APIModel, RequestModel
from rh.modules.agencies.models import MembershipPosition
from rh.modules.auth.validators import (
    Password,
    check_password_policy,
    normalize_email,
    normalize_phone,
)
from rh.modules.users.rbac import RoleCode

# ----------------------------------------------------------------------------- responses


class MembershipOut(APIModel):
    """The user's membership of an agency (and optionally one of its teams)."""

    agency_id: uuid.UUID
    agency_name: str
    agency_code: str
    team_id: uuid.UUID | None
    team_name: str | None
    position: MembershipPosition
    is_active: bool


class UserOut(APIModel):
    id: uuid.UUID
    email: str | None
    phone: str | None
    full_name: str | None
    is_active: bool
    is_verified: bool
    roles: list[str] = Field(description="Role codes, e.g. `citizen`.")
    permissions: list[str] = Field(description="Permission codes granted by the roles.")
    memberships: list[MembershipOut] = Field(default_factory=list)
    mfa_required: bool = Field(default=False, description="Staff accounts must use two-step login.")
    mfa_enabled: bool = Field(default=False, description="An authenticator app is set up.")
    created_at: datetime
    last_login_at: datetime | None


class MfaCodeIn(RequestModel):
    code: str = Field(min_length=6, max_length=6, pattern=r"^[0-9]+$", examples=["123456"])


class RecoveryCodesOut(APIModel):
    recovery_codes: list[str] = Field(description="Shown once; the old codes stop working.")


class RoleOut(APIModel):
    id: uuid.UUID
    code: str
    name: str
    description: str | None
    permissions: list[str]


# ----------------------------------------------------------------------------- requests


class UserSelfUpdate(RequestModel):
    """``PATCH /users/me``. Only ``full_name`` can change for now; email/phone changes
    need a verification flow (later sprint) and are rejected as unknown fields."""

    full_name: str = Field(min_length=1, max_length=200)


class PasswordChange(RequestModel):
    current_password: Password
    new_password: Password

    @field_validator("new_password")
    @classmethod
    def _policy(cls, value: str) -> str:
        return check_password_policy(value)


class MembershipIn(RequestModel):
    agency_id: uuid.UUID
    team_id: uuid.UUID | None = None
    position: MembershipPosition = MembershipPosition.OFFICER


class UserCreate(RequestModel):
    """``POST /users`` (administrators): create a staff account."""

    email: str = Field(min_length=3, max_length=320)
    full_name: str = Field(min_length=1, max_length=200)
    password: Password
    phone: str | None = Field(default=None, max_length=32)
    roles: list[RoleCode] = Field(min_length=1, max_length=len(RoleCode))
    membership: MembershipIn | None = None

    @field_validator("email")
    @classmethod
    def _email(cls, value: str) -> str:
        return normalize_email(value)

    @field_validator("phone")
    @classmethod
    def _phone(cls, value: str | None) -> str | None:
        return normalize_phone(value) if value else None

    @field_validator("password")
    @classmethod
    def _policy(cls, value: str) -> str:
        return check_password_policy(value)


class UserAdminUpdate(RequestModel):
    """``PATCH /users/{user_id}`` (administrators)."""

    full_name: str | None = Field(default=None, min_length=1, max_length=200)
    is_active: bool | None = None


class UserRolesUpdate(RequestModel):
    """``PUT /users/{user_id}/roles``: the complete new role set."""

    roles: list[RoleCode] = Field(min_length=1, max_length=len(RoleCode))
