"""Enquiries from the public contact form (audit F-34).

Stored only (no email is sent). The client IP is kept as an HMAC (key derived for this
purpose only), enough to spot abuse from one address without storing the address.
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from rh.core.db import Base, UUIDPrimaryKeyMixin

ENQUIRY_TOPICS = ("General", "Partnerships", "Accessibility")


class Enquiry(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "enquiries"
    __table_args__ = (
        CheckConstraint(
            "topic IN ('General', 'Partnerships', 'Accessibility')", name="topic_values"
        ),
        CheckConstraint("email = lower(email)", name="email_lowercase"),
    )

    email: Mapped[str] = mapped_column(String(320))
    topic: Mapped[str] = mapped_column(String(32))
    message: Mapped[str] = mapped_column(Text)
    ip_hash: Mapped[str | None] = mapped_column(String(64), index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True
    )
