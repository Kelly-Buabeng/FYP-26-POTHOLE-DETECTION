"""Auth persistence: refresh tokens (rotation/revocation), OTP codes and 2FA recovery codes."""

from __future__ import annotations

import uuid
from datetime import datetime
from enum import StrEnum

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from rh.core.db import Base, TimestampMixin, UUIDPrimaryKeyMixin, pg_enum
from rh.modules.users.models import User


class OtpPurpose(StrEnum):
    LOGIN = "login"
    VERIFY_PHONE = "verify_phone"


class RefreshToken(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """One issued refresh token. ``id`` is the token's ``jti`` claim.

    Rotation: when a token is used, set ``revoked_at`` and ``replaced_by_id`` to the
    new token's id. Re-use of a revoked token signals theft (revoke the chain).
    """

    __tablename__ = "refresh_tokens"

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    replaced_by_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("refresh_tokens.id", ondelete="SET NULL")
    )
    user_agent: Mapped[str | None] = mapped_column(String(512))
    ip_address: Mapped[str | None] = mapped_column(String(45))

    user: Mapped[User] = relationship()

    @property
    def is_revoked(self) -> bool:
        return self.revoked_at is not None


class OtpCode(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A one-time code sent by SMS. Only a hash of the code is stored."""

    __tablename__ = "otp_codes"
    __table_args__ = (
        Index("ix_otp_codes_phone_purpose", "phone", "purpose"),
        CheckConstraint("attempts >= 0", name="attempts_non_negative"),
    )

    phone: Mapped[str] = mapped_column(String(16))
    code_hash: Mapped[str] = mapped_column(String(255))
    purpose: Mapped[OtpPurpose] = mapped_column(pg_enum(OtpPurpose, "otp_purpose"))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    attempts: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    consumed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class MfaRecoveryCode(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A single-use two-step-login recovery code (shown to the user once).

    Only an HMAC of the normalised code is stored (``rh.modules.auth.mfa``); ``used_at``
    is set when it is spent. All of a user's codes are replaced when new ones are
    generated and deleted when an administrator resets the user's 2FA.
    """

    __tablename__ = "mfa_recovery_codes"

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    code_hash: Mapped[str] = mapped_column(String(64), unique=True)
    used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
