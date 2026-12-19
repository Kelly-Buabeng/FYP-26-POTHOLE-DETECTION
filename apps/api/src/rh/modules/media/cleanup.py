"""Delete abandoned uploads (review item D-04).

An upload slot that is never used, a file that is rejected, or a photo that is uploaded
but never attached to a report would otherwise stay in the bucket and as a
``report_media`` row forever (storage cost, and personal data kept without a purpose,
Ghana Data Protection Act 2012). This job removes, file first and then row:

* ``pending`` slots older than ``UPLOAD_URL_TTL_SECONDS`` + 1 hour (the upload URL has
  long expired; a file that did arrive is deleted too);
* ``rejected`` / ``failed`` uploads older than that (their file is normally deleted
  already; deleting again is harmless);
* ``uploaded`` / ``ready`` media with no report after
  ``UPLOAD_UNATTACHED_RETENTION_HOURS`` (default 24).

Media attached to a report is never touched. Rows are taken with
``FOR UPDATE SKIP LOCKED``, so a report being submitted at the same moment (which locks
its media) is skipped and picked up, if still unattached, by the next run. If deleting a
file fails the row is kept and retried next run.

Run it periodically (e.g. hourly cron / scheduled container)::

    python -m rh.modules.media.cleanup

With S3 storage also add a bucket lifecycle rule as a backstop (for example: abort
incomplete multipart uploads after 1 day).
"""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from sqlalchemy import and_, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from rh.core.config import Settings, get_settings
from rh.modules.media.models import ReportMedia, UploadStatus
from rh.modules.media.storage import StorageBackend, build_storage

logger = logging.getLogger(__name__)

PENDING_GRACE = timedelta(hours=1)
BATCH_SIZE = 200
_DEAD = (UploadStatus.PENDING, UploadStatus.REJECTED, UploadStatus.FAILED)
_UNATTACHED = (UploadStatus.UPLOADED, UploadStatus.READY, UploadStatus.PROCESSING)


@dataclass
class CleanupResult:
    deleted: int = 0
    failed: int = 0


def _abandoned(settings: Settings, now: datetime):  # type: ignore[no-untyped-def]
    dead_before = now - timedelta(seconds=settings.upload_url_ttl_seconds) - PENDING_GRACE
    unattached_before = now - timedelta(hours=settings.upload_unattached_retention_hours)
    return and_(
        ReportMedia.report_id.is_(None),
        or_(
            and_(ReportMedia.upload_status.in_(_DEAD), ReportMedia.created_at < dead_before),
            and_(
                ReportMedia.upload_status.in_(_UNATTACHED),
                ReportMedia.created_at < unattached_before,
            ),
        ),
    )


async def purge_abandoned_uploads(
    session: AsyncSession,
    storage: StorageBackend,
    settings: Settings | None = None,
    *,
    now: datetime | None = None,
    max_batches: int = 1000,
) -> CleanupResult:
    """Delete abandoned uploads (see module doc). Commits after every batch."""
    settings = settings or get_settings()
    now = now or datetime.now(UTC)
    result = CleanupResult()
    skip: set[object] = set()  # rows whose file could not be deleted this run
    for _ in range(max_batches):
        stmt = (
            select(ReportMedia)
            .where(_abandoned(settings, now))
            .order_by(ReportMedia.created_at)
            .limit(BATCH_SIZE)
            .with_for_update(skip_locked=True)
        )
        if skip:
            stmt = stmt.where(ReportMedia.id.not_in(skip))
        rows = list((await session.scalars(stmt)).all())
        if not rows:
            break
        for media in rows:
            try:
                await storage.delete(media.storage_key)
            except Exception as exc:
                result.failed += 1
                skip.add(media.id)
                logger.warning(
                    "upload cleanup: could not delete file",
                    extra={"media_id": str(media.id), "error": type(exc).__name__},
                )
                continue
            await session.delete(media)
            result.deleted += 1
        await session.commit()
    logger.info(
        "upload cleanup finished", extra={"deleted": result.deleted, "failed": result.failed}
    )
    return result


async def main() -> None:  # pragma: no cover - thin CLI wrapper, logic tested above
    import rh.models  # noqa: F401 - register every ORM model (Report <-> ReportMedia)
    from rh.core.db import dispose_engine, get_sessionmaker
    from rh.core.logging import configure_logging

    settings = get_settings()
    configure_logging(settings.log_level)
    try:
        async with get_sessionmaker()() as session:
            await purge_abandoned_uploads(session, build_storage(settings), settings)
    finally:
        await dispose_engine()


if __name__ == "__main__":  # pragma: no cover
    asyncio.run(main())
