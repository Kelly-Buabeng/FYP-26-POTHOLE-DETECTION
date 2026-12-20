"""Preferences, follows, saved areas and notifications (audit F-27, F-28).

Notifications are generated from applied staff actions (``rh.modules.web.actions``):

* the reporter gets ``Report status`` when their report changes stage, and
  ``Evidence request`` when staff ask for more information;
* followers of an incident get ``Followed incident`` when its primary report changes
  stage.

Each recipient's ``topics`` preference is respected (no preferences row = all topics).
The actor never notifies themselves. Text is the lifecycle doc's citizen wording or the
staff's message to the reporter; staff reasons are never copied.
"""

from __future__ import annotations

import uuid
from collections.abc import Sequence
from datetime import UTC, datetime

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from rh.core.errors import ConflictError, NotFoundError
from rh.core.web_contract import WebListParams, keyset_page
from rh.modules.engagement.models import (
    TOPICS,
    IncidentFollow,
    Notification,
    SavedArea,
    UserPreferences,
)
from rh.modules.incidents.models import Incident
from rh.modules.reports.lifecycle import CITIZEN_STAGE_TEXT, ReportStage
from rh.modules.reports.models import Report

MAX_FOLLOWS = 200
MAX_SAVED_AREAS = 20

REPORT_STATUS = "Report status"
EVIDENCE_REQUEST = "Evidence request"
FOLLOWED_INCIDENT = "Followed incident"


# ----------------------------------------------------------------------------- preferences


async def get_preferences(session: AsyncSession, user_id: uuid.UUID) -> UserPreferences:
    prefs = await session.get(UserPreferences, user_id)
    if prefs is None:
        prefs = UserPreferences(
            user_id=user_id, use_location=True, private_profile=True, topics=list(TOPICS)
        )
    return prefs


async def update_preferences(
    session: AsyncSession,
    user_id: uuid.UUID,
    *,
    location: bool | None,
    private: bool | None,
    topics: Sequence[str] | None,
) -> UserPreferences:
    prefs = await session.get(UserPreferences, user_id, with_for_update=True)
    if prefs is None:
        prefs = await get_preferences(session, user_id)
        session.add(prefs)
    if location is not None:
        prefs.use_location = location
    if private is not None:
        prefs.private_profile = private
    if topics is not None:
        # Keep the web's order, drop duplicates.
        prefs.topics = [t for t in TOPICS if t in set(topics)]
    prefs.updated_at = datetime.now(UTC)
    await session.commit()
    return prefs


async def _topics_by_user(
    session: AsyncSession, user_ids: set[uuid.UUID]
) -> dict[uuid.UUID, set[str]]:
    rows = await session.execute(
        select(UserPreferences.user_id, UserPreferences.topics).where(
            UserPreferences.user_id.in_(user_ids)
        )
    )
    found = {user_id: set(topics) for user_id, topics in rows.all()}
    return {uid: found.get(uid, set(TOPICS)) for uid in user_ids}


# ----------------------------------------------------------------------------- follows


async def list_follows(session: AsyncSession, user_id: uuid.UUID) -> list[uuid.UUID]:
    rows = await session.execute(
        select(IncidentFollow.incident_id)
        .where(IncidentFollow.user_id == user_id)
        .order_by(IncidentFollow.created_at, IncidentFollow.incident_id)
    )
    return list(rows.scalars().all())


async def follow(session: AsyncSession, user_id: uuid.UUID, incident_id: uuid.UUID) -> bool:
    """Follow an incident; ``False`` if already followed."""
    if await session.get(Incident, incident_id) is None:
        raise NotFoundError("Incident not found.", code="INCIDENT_NOT_FOUND")
    existing = await session.scalar(
        select(IncidentFollow.id).where(
            IncidentFollow.user_id == user_id, IncidentFollow.incident_id == incident_id
        )
    )
    if existing is not None:
        return False
    count = await session.scalar(
        select(func.count()).select_from(IncidentFollow).where(IncidentFollow.user_id == user_id)
    )
    if (count or 0) >= MAX_FOLLOWS:
        raise ConflictError(
            f"You can follow at most {MAX_FOLLOWS} incidents.", code="FOLLOW_LIMIT_REACHED"
        )
    session.add(IncidentFollow(user_id=user_id, incident_id=incident_id))
    await session.commit()
    return True


async def unfollow(session: AsyncSession, user_id: uuid.UUID, incident_id: uuid.UUID) -> None:
    row = await session.scalar(
        select(IncidentFollow).where(
            IncidentFollow.user_id == user_id, IncidentFollow.incident_id == incident_id
        )
    )
    if row is not None:
        await session.delete(row)
        await session.commit()


# ----------------------------------------------------------------------------- saved areas


async def list_saved_areas(session: AsyncSession, user_id: uuid.UUID) -> list[SavedArea]:
    rows = await session.execute(
        select(SavedArea)
        .where(SavedArea.user_id == user_id)
        .order_by(SavedArea.created_at, SavedArea.id)
    )
    return list(rows.scalars().all())


async def add_saved_area(session: AsyncSession, user_id: uuid.UUID, name: str) -> SavedArea:
    existing = await session.scalar(
        select(SavedArea).where(
            SavedArea.user_id == user_id, func.lower(SavedArea.name) == name.lower()
        )
    )
    if existing is not None:
        return existing
    count = await session.scalar(
        select(func.count()).select_from(SavedArea).where(SavedArea.user_id == user_id)
    )
    if (count or 0) >= MAX_SAVED_AREAS:
        raise ConflictError(
            f"You can save at most {MAX_SAVED_AREAS} areas.", code="SAVED_AREA_LIMIT_REACHED"
        )
    area = SavedArea(user_id=user_id, name=name)
    session.add(area)
    await session.commit()
    return area


async def remove_saved_area(session: AsyncSession, user_id: uuid.UUID, area_id: uuid.UUID) -> None:
    area = await session.scalar(
        select(SavedArea).where(SavedArea.id == area_id, SavedArea.user_id == user_id)
    )
    if area is None:
        raise NotFoundError("Saved area not found.", code="SAVED_AREA_NOT_FOUND")
    await session.delete(area)
    await session.commit()


# ----------------------------------------------------------------------------- notifications


async def list_notifications(
    session: AsyncSession, user_id: uuid.UUID, params: WebListParams, *, unread_only: bool
) -> tuple[list[Notification], str | None, int]:
    stmt = select(Notification).where(Notification.recipient_id == user_id)
    if unread_only:
        stmt = stmt.where(Notification.read_at.is_(None))
    return await keyset_page(
        session,
        stmt,
        updated_col=Notification.created_at,
        id_col=Notification.id,
        params=params,
    )


async def mark_read(
    session: AsyncSession, user_id: uuid.UUID, notification_id: uuid.UUID
) -> Notification:
    note = await session.scalar(
        select(Notification).where(
            Notification.id == notification_id, Notification.recipient_id == user_id
        )
    )
    if note is None:
        raise NotFoundError("Notification not found.", code="NOTIFICATION_NOT_FOUND")
    if note.read_at is None:
        note.read_at = datetime.now(UTC)
        await session.commit()
    return note


async def mark_all_read(session: AsyncSession, user_id: uuid.UUID) -> int:
    result = await session.execute(
        update(Notification)
        .where(Notification.recipient_id == user_id, Notification.read_at.is_(None))
        .values(read_at=datetime.now(UTC))
        .execution_options(synchronize_session=False)
    )
    await session.commit()
    return int(result.rowcount or 0)  # type: ignore[attr-defined]


async def notify_report_change(
    session: AsyncSession,
    report: Report,
    *,
    actor_id: uuid.UUID,
    to_stage: ReportStage | None,
    evidence_message: str | None,
) -> None:
    """Queue the notifications for an applied staff action (same transaction)."""
    wanted: list[tuple[uuid.UUID, str, str, str, str, uuid.UUID]] = []
    if report.reporter_id is not None and report.reporter_id != actor_id:
        if to_stage is not None:
            wanted.append(
                (
                    report.reporter_id,
                    REPORT_STATUS,
                    f"report.stage.{to_stage.value}",
                    f"{report.reference} · {CITIZEN_STAGE_TEXT[to_stage]}",
                    "report",
                    report.id,
                )
            )
        if evidence_message is not None:
            wanted.append(
                (
                    report.reporter_id,
                    EVIDENCE_REQUEST,
                    "report.evidence_requested",
                    f"{report.reference} · {evidence_message}",
                    "report",
                    report.id,
                )
            )
    if to_stage is not None:
        incident = await session.scalar(
            select(Incident).where(Incident.primary_report_id == report.id)
        )
        if incident is not None:
            followers = await session.execute(
                select(IncidentFollow.user_id).where(IncidentFollow.incident_id == incident.id)
            )
            for user_id in followers.scalars():
                if user_id in (actor_id, report.reporter_id):
                    continue
                wanted.append(
                    (
                        user_id,
                        FOLLOWED_INCIDENT,
                        f"incident.stage.{to_stage.value}",
                        f"{incident.title} · {CITIZEN_STAGE_TEXT[to_stage]}",
                        "incident",
                        incident.id,
                    )
                )
    if not wanted:
        return
    topics = await _topics_by_user(session, {w[0] for w in wanted})
    for recipient, topic, key, text, entity_type, entity_id in wanted:
        if topic in topics[recipient]:
            session.add(
                Notification(
                    recipient_id=recipient,
                    topic=topic,
                    message_key=key,
                    text=text[:500],
                    entity_type=entity_type,
                    entity_id=entity_id,
                )
            )
