"""Citizen preferences, follows, saved areas and notifications (audit F-27, F-28).

Only settings that matter to the server are stored. Device settings from the web's
account page (large text, reduced motion, save data, local saving) stay on the device.
Data export and account deletion are out of scope until a privacy decision is made.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column

from rh.core.db import Base, UUIDPrimaryKeyMixin

#: The web's notification topics (``citizen/service.ts`` ``topics``), exactly.
TOPICS = (
    "Report status",
    "Evidence request",
    "Maintenance",
    "Followed incident",
    "Saved area",
    "Announcement",
)


class UserPreferences(Base):
    __tablename__ = "user_preferences"

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    #: The web's "location" toggle: offer the device location when reporting.
    use_location: Mapped[bool] = mapped_column(Boolean, default=True, server_default="true")
    #: The web's "private" toggle: keep the reporter's name off anything shared.
    private_profile: Mapped[bool] = mapped_column(Boolean, default=True, server_default="true")
    topics: Mapped[list[str]] = mapped_column(ARRAY(String(32)))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class IncidentFollow(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "incident_follows"
    __table_args__ = (UniqueConstraint("user_id", "incident_id"),)

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    incident_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("incidents.id", ondelete="CASCADE"), index=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class SavedArea(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "saved_areas"
    __table_args__ = (
        Index("uq_saved_areas_user_name", "user_id", text("lower(name)"), unique=True),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    name: Mapped[str] = mapped_column(String(100))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Notification(UUIDPrimaryKeyMixin, Base):
    """An in-app notification. ``text`` is citizen-safe wording, never a staff reason."""

    __tablename__ = "notifications"
    __table_args__ = (
        Index("ix_notifications_recipient_created", "recipient_id", "created_at"),
        CheckConstraint(
            "topic IN (" + ", ".join("'" + t + "'" for t in TOPICS) + ")",
            name="topic_values",
        ),
    )

    recipient_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    topic: Mapped[str] = mapped_column(String(32))
    message_key: Mapped[str] = mapped_column(String(64))
    text: Mapped[str] = mapped_column(String(500))
    entity_type: Mapped[str | None] = mapped_column(String(16))
    entity_id: Mapped[uuid.UUID | None] = mapped_column()
    # Set in Python so notifications created in one transaction still sort in order.
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), server_default=func.now()
    )
    read_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
