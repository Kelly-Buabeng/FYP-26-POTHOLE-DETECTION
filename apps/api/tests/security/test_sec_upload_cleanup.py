"""D-04: abandoned uploads are deleted (file and row); attached media never is."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from rh.core.config import get_settings
from rh.modules.media.cleanup import purge_abandoned_uploads
from rh.modules.media.models import ReportMedia
from rh.modules.media.storage import LocalStorageBackend
from rh.seed import seed_rbac
from tests.factories import JPEG_BYTES, create_media, create_report, create_user

NOW = datetime.now(UTC)


@pytest.fixture
def storage(tmp_path: Path) -> LocalStorageBackend:
    return LocalStorageBackend(tmp_path, upload_path_template="/u/{media_id}")


async def _media(
    db: AsyncSession,
    storage: LocalStorageBackend,
    *,
    status: str,
    age: timedelta,
    attached: bool = False,
    with_file: bool = True,
) -> ReportMedia:
    user = await create_user(db)
    report = await create_report(db, reporter=user) if attached else None
    media = await create_media(db, uploaded_by=user, upload_status=status, report=report)
    await db.execute(
        update(ReportMedia).where(ReportMedia.id == media.id).values(created_at=NOW - age)
    )
    if with_file:
        await storage.write(media.storage_key, JPEG_BYTES)
    return media


async def _exists(db: AsyncSession, media_id: uuid.UUID) -> bool:
    return (await db.scalar(select(ReportMedia.id).where(ReportMedia.id == media_id))) is not None


async def test_cleanup_deletes_only_abandoned_uploads(
    db_session: AsyncSession, storage: LocalStorageBackend
) -> None:
    await seed_rbac(db_session)
    settings = get_settings()  # upload TTL 600 s, unattached retention 24 h
    old = timedelta(hours=2)
    stale_pending = await _media(db_session, storage, status="pending", age=old)
    stale_pending_no_file = await _media(
        db_session, storage, status="pending", age=old, with_file=False
    )
    stale_rejected = await _media(db_session, storage, status="rejected", age=old)
    stale_unattached = await _media(db_session, storage, status="uploaded", age=timedelta(days=2))
    keep = [
        await _media(db_session, storage, status="pending", age=timedelta(minutes=5)),
        await _media(db_session, storage, status="uploaded", age=timedelta(hours=3)),
        await _media(db_session, storage, status="uploaded", age=timedelta(days=30), attached=True),
        await _media(db_session, storage, status="ready", age=timedelta(days=30), attached=True),
    ]

    result = await purge_abandoned_uploads(db_session, storage, settings, now=NOW)

    removed = [stale_pending, stale_pending_no_file, stale_rejected, stale_unattached]
    assert result.deleted == len(removed) and result.failed == 0
    for media in removed:
        assert not await _exists(db_session, media.id)
        assert not await storage.exists(media.storage_key)
    for media in keep:
        assert await _exists(db_session, media.id)
        assert await storage.exists(media.storage_key)

    # Idempotent: nothing left to do.
    again = await purge_abandoned_uploads(db_session, storage, settings, now=NOW)
    assert again.deleted == 0


async def test_retention_setting_is_respected(
    db_session: AsyncSession, storage: LocalStorageBackend
) -> None:
    await seed_rbac(db_session)
    media = await _media(db_session, storage, status="uploaded", age=timedelta(hours=3))
    short = get_settings().model_copy(update={"upload_unattached_retention_hours": 2})
    result = await purge_abandoned_uploads(db_session, storage, short, now=NOW)
    assert result.deleted == 1
    assert not await _exists(db_session, media.id)


async def test_file_delete_failure_keeps_the_row(
    db_session: AsyncSession, storage: LocalStorageBackend
) -> None:
    await seed_rbac(db_session)
    bad = await _media(db_session, storage, status="pending", age=timedelta(hours=2))
    good = await _media(db_session, storage, status="pending", age=timedelta(hours=2))

    class FlakyStorage(LocalStorageBackend):
        async def delete(self, key: str) -> None:
            if key == bad.storage_key:
                raise OSError("storage unavailable")
            await super().delete(key)

    flaky = FlakyStorage(storage.root, upload_path_template="/u/{media_id}")
    result = await purge_abandoned_uploads(db_session, flaky, get_settings(), now=NOW)
    assert (result.deleted, result.failed) == (1, 1)
    assert await _exists(db_session, bad.id)  # retried next run
    assert not await _exists(db_session, good.id)
