"""Single-use account codes sent by email (F-09, F-10).

One table for the three purposes. Only an HMAC of the code is stored (key derived from
``JWT_SECRET_KEY`` for this purpose only; the email and purpose are part of the MAC, so
a hash cannot be replayed for another address or purpose). A code is spent when used,
dead after ``ACCOUNT_CODE_MAX_ATTEMPTS`` wrong tries, and replaced (revoked) when a new
one is requested.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from enum import StrEnum

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from rh.core.db import Base, TimestampMixin, UUIDPrimaryKeyMixin


class CodePurpose(StrEnum):
    VERIFY_EMAIL = "verify_email"
    RESET_PASSWORD = "reset_password"  # noqa: S105 - a purpose label, not a secret
    STAFF_INVITE = "staff_invite"


class AccountCode(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "account_codes"
    __table_args__ = (
        CheckConstraint(
            "purpose IN ('verify_email', 'reset_password', 'staff_invite')",
            name="purpose_values",
        ),
        CheckConstraint("attempts >= 0", name="attempts_non_negative"),
        CheckConstraint("email = lower(email)", name="email_lowercase"),
        Index("ix_account_codes_email_purpose", "email", "purpose"),
    )

    purpose: Mapped[str] = mapped_column(String(24))
    email: Mapped[str] = mapped_column(String(320))
    #: The account (verification, reset). Null for an invitation until it is accepted.
    user_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    code_hash: Mapped[str] = mapped_column(String(64))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    attempts: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    consumed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # Staff invitations only.
    created_by_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL")
    )
    role: Mapped[str | None] = mapped_column(String(64))
    agency_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("agencies.id", ondelete="CASCADE")
    )
    team_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("teams.id", ondelete="SET NULL"))
    full_name: Mapped[str | None] = mapped_column(String(200))
