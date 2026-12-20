"""Request/response shapes for account emails.

The shared ``/auth/*`` bodies use single-word fields (``email``, ``code``, ``password``)
plus ``full_name``, so they read the same for the web and the mobile app. The
administrator's invitation routes live under ``/web`` and are camelCase.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Literal

from pydantic import Field, field_validator

from rh.core.schemas import APIModel, RequestModel
from rh.core.web_contract import CamelModel, CamelRequestModel
from rh.modules.auth.validators import (
    Password,
    check_password_policy,
    normalize_email,
)
from rh.modules.users.rbac import RoleCode

Code = Field(pattern=r"^\d{6}$", description="The 6-digit code from the email.")


class _EmailModel(RequestModel):
    email: str = Field(min_length=3, max_length=320)

    @field_validator("email")
    @classmethod
    def _email(cls, value: str) -> str:
        return normalize_email(value)


class EmailRequest(_EmailModel):
    pass


class CodeConfirm(_EmailModel):
    code: str = Code


class PasswordResetRequest(CodeConfirm):
    password: Password = Field(description="10-128 characters, not only digits.")

    @field_validator("password")
    @classmethod
    def _policy(cls, value: str) -> str:
        return check_password_policy(value)


class InvitationAccept(PasswordResetRequest):
    full_name: str | None = Field(default=None, min_length=1, max_length=200)


class Accepted(APIModel):
    """Always the same answer, whether or not the address has an account."""

    status: Literal["accepted"] = "accepted"


class Done(APIModel):
    status: Literal["verified", "password_reset", "valid"]


class InvitationCreate(CamelRequestModel):
    email: str = Field(min_length=3, max_length=320)
    role: Literal[RoleCode.AUTHORITY_OFFICER, RoleCode.SUPERVISOR]
    agency_id: uuid.UUID
    team_id: uuid.UUID | None = None
    full_name: str | None = Field(default=None, min_length=1, max_length=200)

    @field_validator("email")
    @classmethod
    def _email(cls, value: str) -> str:
        return normalize_email(value)


class InvitationOut(CamelModel):
    id: uuid.UUID
    email: str
    role: str
    agency_id: uuid.UUID
    team_id: uuid.UUID | None
    expires_at: datetime
    status: Literal["pending", "accepted", "revoked", "expired"]
