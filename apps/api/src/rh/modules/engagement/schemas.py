"""Web shapes (camelCase) for preferences, follows, saved areas and notifications."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Literal

from pydantic import Field

from rh.core.web_contract import CamelModel, CamelRequestModel

Topic = Literal[
    "Report status",
    "Evidence request",
    "Maintenance",
    "Followed incident",
    "Saved area",
    "Announcement",
]


class SavedAreaOut(CamelModel):
    id: uuid.UUID
    name: str


class SavedAreaIn(CamelRequestModel):
    name: str = Field(min_length=1, max_length=100)


class PreferencesOut(CamelModel):
    """Server-side settings. Large text, reduced motion, save data and local saving are
    device settings and are not stored here."""

    location: bool
    private: bool
    topics: list[Topic]
    saved_areas: list[SavedAreaOut]
    following: list[uuid.UUID]


class PreferencesUpdate(CamelRequestModel):
    """Partial update. Device settings (`large`, `reduce`, `saveData`, `local`) and
    anything else unknown are a 422."""

    location: bool | None = None
    private: bool | None = None
    topics: list[Topic] | None = Field(default=None, max_length=6)


class NotificationOut(CamelModel):
    """The web's ``Notification`` plus its ``AlertItem`` fields (topic, text, href)."""

    id: uuid.UUID
    recipient_id: uuid.UUID
    message_key: str
    topic: Topic
    text: str
    entity_type: Literal["report", "incident"] | None
    entity_id: uuid.UUID | None
    href: str | None = Field(description="Web route, e.g. `reports/<id>`.")
    created_at: datetime
    read_at: datetime | None


class MarkAllRead(CamelModel):
    updated: int
