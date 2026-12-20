"""Web routes for preferences, follows, saved areas and notifications (F-27, F-28).

camelCase, under ``/api/v1/web`` like the rest of the web contract. Everything is the
caller's own data: ids of other people's rows are 404.
"""

from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Query, Response, status

from rh.core.db import SessionDep
from rh.core.schemas import ErrorResponse
from rh.core.web_contract import WebList, WebPage
from rh.modules.auth.dependencies import CurrentUser
from rh.modules.engagement import service
from rh.modules.engagement.models import Notification, UserPreferences
from rh.modules.engagement.schemas import (
    MarkAllRead,
    NotificationOut,
    PreferencesOut,
    PreferencesUpdate,
    SavedAreaIn,
    SavedAreaOut,
)

router = APIRouter(prefix="/web", tags=["web"])


def _err(description: str) -> dict[str, object]:
    return {"model": ErrorResponse, "description": description}


AUTH: dict[int | str, dict[str, object]] = {
    401: _err("`NOT_AUTHENTICATED`, `INVALID_TOKEN`, `TOKEN_EXPIRED` or `MFA_REQUIRED`."),
    403: _err("`ACCOUNT_DISABLED`."),
}


async def _preferences_out(session: SessionDep, prefs: UserPreferences) -> PreferencesOut:
    areas = await service.list_saved_areas(session, prefs.user_id)
    return PreferencesOut(
        location=prefs.use_location,
        private=prefs.private_profile,
        topics=prefs.topics,  # type: ignore[arg-type]
        saved_areas=[SavedAreaOut(id=a.id, name=a.name) for a in areas],
        following=await service.list_follows(session, prefs.user_id),
    )


@router.get(
    "/users/me/preferences",
    response_model=PreferencesOut,
    summary="My preferences (web)",
    responses=AUTH,
)
async def get_preferences(user: CurrentUser, session: SessionDep) -> PreferencesOut:
    """Defaults when never saved: `location` and `private` true, every topic on."""
    return await _preferences_out(session, await service.get_preferences(session, user.id))


@router.patch(
    "/users/me/preferences",
    response_model=PreferencesOut,
    summary="Update my preferences (web)",
    responses={**AUTH, 422: _err("`VALIDATION_ERROR` (unknown topic or device-only field).")},
)
async def update_preferences(
    body: PreferencesUpdate, user: CurrentUser, session: SessionDep
) -> PreferencesOut:
    prefs = await service.update_preferences(
        session, user.id, location=body.location, private=body.private, topics=body.topics
    )
    return await _preferences_out(session, prefs)


@router.put(
    "/users/me/follows/{incident_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Follow an incident (web)",
    responses={
        **AUTH,
        404: _err("`INCIDENT_NOT_FOUND`."),
        409: _err("`FOLLOW_LIMIT_REACHED`."),
    },
)
async def follow(incident_id: uuid.UUID, user: CurrentUser, session: SessionDep) -> Response:
    """Idempotent. Followers get `Followed incident` notifications on stage changes."""
    await service.follow(session, user.id, incident_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.delete(
    "/users/me/follows/{incident_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Stop following an incident (web)",
    responses=AUTH,
)
async def unfollow(incident_id: uuid.UUID, user: CurrentUser, session: SessionDep) -> Response:
    await service.unfollow(session, user.id, incident_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/users/me/saved-areas",
    response_model=SavedAreaOut,
    status_code=status.HTTP_201_CREATED,
    summary="Save an area (web)",
    responses={**AUTH, 409: _err("`SAVED_AREA_LIMIT_REACHED`.")},
)
async def add_saved_area(body: SavedAreaIn, user: CurrentUser, session: SessionDep) -> SavedAreaOut:
    """Area names as the web shows them (e.g. `Osu`). Saving the same name again returns
    the existing one."""
    area = await service.add_saved_area(session, user.id, body.name)
    return SavedAreaOut(id=area.id, name=area.name)


@router.delete(
    "/users/me/saved-areas/{area_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Remove a saved area (web)",
    responses={**AUTH, 404: _err("`SAVED_AREA_NOT_FOUND`.")},
)
async def remove_saved_area(area_id: uuid.UUID, user: CurrentUser, session: SessionDep) -> Response:
    await service.remove_saved_area(session, user.id, area_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


def notification_out(note: Notification) -> NotificationOut:
    href = None
    if note.entity_type == "report" and note.entity_id:
        href = f"reports/{note.entity_id}"
    elif note.entity_type == "incident" and note.entity_id:
        href = f"explore/incidents/{note.entity_id}"
    return NotificationOut(
        id=note.id,
        recipient_id=note.recipient_id,
        message_key=note.message_key,
        topic=note.topic,  # type: ignore[arg-type]
        text=note.text,
        entity_type=note.entity_type,  # type: ignore[arg-type]
        entity_id=note.entity_id,
        href=href,
        created_at=note.created_at,
        read_at=note.read_at,
    )


@router.get(
    "/notifications",
    response_model=WebPage[NotificationOut],
    summary="My notifications (web)",
    responses={**AUTH, 422: _err("`VALIDATION_ERROR` or `INVALID_CURSOR`.")},
)
async def list_notifications(
    params: WebList,
    user: CurrentUser,
    session: SessionDep,
    unread: Annotated[bool, Query(description="Only unread ones.")] = False,
) -> WebPage[NotificationOut]:
    """Newest first by default (`sort` orders by creation time)."""
    rows, next_cursor, total = await service.list_notifications(
        session, user.id, params, unread_only=unread
    )
    return WebPage[NotificationOut].build(
        [notification_out(n) for n in rows], next_cursor=next_cursor, total=total
    )


@router.post(
    "/notifications/read-all",
    response_model=MarkAllRead,
    summary="Mark all my notifications read (web)",
    responses=AUTH,
)
async def mark_all_read(user: CurrentUser, session: SessionDep) -> MarkAllRead:
    return MarkAllRead(updated=await service.mark_all_read(session, user.id))


@router.post(
    "/notifications/{notification_id}/read",
    response_model=NotificationOut,
    summary="Mark a notification read (web)",
    responses={**AUTH, 404: _err("`NOTIFICATION_NOT_FOUND`.")},
)
async def mark_read(
    notification_id: uuid.UUID, user: CurrentUser, session: SessionDep
) -> NotificationOut:
    return notification_out(await service.mark_read(session, user.id, notification_id))
