"""Media business logic: upload slots, upload confirmation, attaching media to reports.

Flow (PLAN.md §3, step 2):

1. ``POST /uploads`` -> :func:`create_upload` validates type/size, creates a
   ``report_media`` row (``pending``) and returns a short-lived upload target.
2. The client uploads the bytes:
   * S3: ``PUT`` straight to the presigned URL, then ``POST /uploads/{id}/complete``
     (:func:`complete_upload` checks the object exists and marks it ``uploaded``);
   * local backend: ``PUT /uploads/{id}/content`` (:func:`store_local_content`), which
     also marks it ``uploaded``.
3. ``POST /reports`` with ``media_ids``: the reports service calls
   :func:`lock_attachable_media` and :func:`attach_media`.

Other modules use the functions here, never ``ReportMedia`` directly (modules README,
rule 4). ``ReportMedia`` is re-exported for type hints.

Sprint 2+ / ML-worker TODOs: thumbnails, face/plate blurring, EXIF/time/GPS checks,
image moderation and pothole detection (``processing`` -> ``ready``/``rejected``),
cleanup of ``pending`` rows whose upload never arrived.
"""

from __future__ import annotations

import hashlib
import uuid
from collections.abc import Sequence
from datetime import UTC, datetime, timedelta
from pathlib import PurePath

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from rh.core.config import Settings
from rh.core.errors import (
    ConflictError,
    NotFoundError,
    PayloadTooLargeError,
    UnsupportedMediaTypeError,
    ValidationAppError,
)
from rh.modules.media.models import MediaType, ReportMedia, UploadStatus
from rh.modules.media.schemas import MediaOut, UploadCreate
from rh.modules.media.storage import LocalStorageBackend, StorageBackend, UploadTarget

__all__ = [
    "ATTACHABLE_STATUSES",
    "ReportMedia",
    "attach_media",
    "complete_upload",
    "create_upload",
    "get_own_media",
    "lock_attachable_media",
    "media_out",
    "store_local_content",
]

#: File extension used in the storage key for each accepted content type.
EXTENSIONS: dict[str, str] = {
    "image/jpeg": "jpg",
    "image/png": "png",
    "image/webp": "webp",
}

#: Bytes read from stored objects for the magic-byte check.
SNIFF_BYTES = 32

#: Media in these states may be attached to a report.
ATTACHABLE_STATUSES = frozenset(
    {UploadStatus.UPLOADED, UploadStatus.PROCESSING, UploadStatus.READY}
)


def _normalise_content_type(value: str) -> str:
    return value.split(";", 1)[0].strip().lower()


def _check_type_and_size(content_type: str, size_bytes: int, settings: Settings) -> None:
    if content_type not in settings.allowed_upload_content_types or content_type not in EXTENSIONS:
        raise UnsupportedMediaTypeError(
            "Only JPEG, PNG and WebP images can be uploaded.",
            details=[
                {
                    "field": "body.content_type",
                    "message": f"Allowed: {', '.join(settings.allowed_upload_content_types)}.",
                    "type": "unsupported_media_type",
                }
            ],
        )
    if size_bytes > settings.max_upload_bytes:
        raise PayloadTooLargeError(
            f"Files may be at most {settings.max_upload_bytes} bytes.",
            code="FILE_TOO_LARGE",
            details=[
                {
                    "field": "body.size_bytes",
                    "message": f"Maximum is {settings.max_upload_bytes} bytes.",
                    "type": "file_too_large",
                }
            ],
        )


def _sniff_image_type(data: bytes) -> str | None:
    """Detect JPEG/PNG/WebP from magic bytes (a cheap guard, not a full validation)."""
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return None


def build_storage_key(media_id: uuid.UUID, content_type: str, now: datetime) -> str:
    return f"reports/{now:%Y}/{now:%m}/{media_id}.{EXTENSIONS[content_type]}"


async def create_upload(
    session: AsyncSession,
    *,
    user_id: uuid.UUID,
    data: UploadCreate,
    storage: StorageBackend,
    settings: Settings,
) -> tuple[ReportMedia, UploadTarget]:
    """Register a pending upload and return it with its upload target. Commits."""
    content_type = _normalise_content_type(data.content_type)
    _check_type_and_size(content_type, data.size_bytes, settings)

    media_id = uuid.uuid4()
    key = build_storage_key(media_id, content_type, datetime.now(UTC))
    media = ReportMedia(
        id=media_id,
        uploaded_by_id=user_id,
        media_type=MediaType.IMAGE,
        storage_key=key,
        original_filename=PurePath(data.filename.replace("\\", "/")).name[:255] or None,
        content_type=content_type,
        size_bytes=data.size_bytes,
        upload_status=UploadStatus.PENDING,
    )
    session.add(media)
    target = await storage.create_upload(
        key, content_type, data.size_bytes, settings.upload_url_ttl_seconds
    )
    await session.commit()
    return media, target


async def get_own_media(
    session: AsyncSession, media_id: uuid.UUID, user_id: uuid.UUID, *, for_update: bool = False
) -> ReportMedia:
    """The caller's media row; 404 ``MEDIA_NOT_FOUND`` for missing or other users' media."""
    stmt = select(ReportMedia).where(ReportMedia.id == media_id)
    if for_update:
        stmt = stmt.with_for_update()
    media = await session.scalar(stmt)
    if media is None or media.uploaded_by_id != user_id:
        raise NotFoundError("Media not found.", code="MEDIA_NOT_FOUND")
    return media


def _ensure_pending(media: ReportMedia) -> None:
    if media.upload_status != UploadStatus.PENDING or media.report_id is not None:
        raise ConflictError(
            "This upload has already been completed.", code="UPLOAD_ALREADY_COMPLETED"
        )


async def store_local_content(
    session: AsyncSession,
    *,
    media: ReportMedia,
    data: bytes,
    content_type: str | None,
    storage: StorageBackend,
    settings: Settings,
) -> ReportMedia:
    """Store bytes uploaded through the API (local backend only). Commits."""
    if not isinstance(storage, LocalStorageBackend):  # pragma: no cover - guarded by the route
        raise NotFoundError()
    _ensure_pending(media)
    if datetime.now(UTC) > media.created_at + timedelta(seconds=settings.upload_url_ttl_seconds):
        raise ConflictError(
            "This upload slot has expired; request a new one.", code="UPLOAD_EXPIRED"
        )
    declared = media.content_type or ""
    if content_type is None or _normalise_content_type(content_type) != declared:
        raise UnsupportedMediaTypeError(
            f"Content-Type must be {declared}, as declared when the upload was created."
        )
    limit = min(media.size_bytes or settings.max_upload_bytes, settings.max_upload_bytes)
    if len(data) > limit:
        raise PayloadTooLargeError(
            f"The file is larger than the declared {limit} bytes.", code="FILE_TOO_LARGE"
        )
    if not data:
        raise ValidationAppError("The uploaded file is empty.", code="EMPTY_FILE")
    if _sniff_image_type(data) != declared:
        raise UnsupportedMediaTypeError(f"The file content is not a valid {declared} image.")

    await storage.write(media.storage_key, data)
    media.sha256 = hashlib.sha256(data).hexdigest()
    media.size_bytes = len(data)
    media.upload_status = UploadStatus.UPLOADED
    await session.commit()
    return media


async def complete_upload(
    session: AsyncSession,
    *,
    media: ReportMedia,
    storage: StorageBackend,
    settings: Settings,
) -> ReportMedia:
    """Confirm a direct-to-storage upload and mark it ``uploaded``. Idempotent. Commits."""
    if media.upload_status != UploadStatus.PENDING:
        return media
    size = await storage.object_size(media.storage_key)
    if size is None:
        raise ConflictError(
            "The file has not been uploaded yet; upload it to the URL first.",
            code="UPLOAD_NOT_RECEIVED",
        )
    limit = min(media.size_bytes or settings.max_upload_bytes, settings.max_upload_bytes)
    if size > limit:
        await storage.delete(media.storage_key)
        media.upload_status = UploadStatus.REJECTED
        await session.commit()
        raise PayloadTooLargeError(
            f"The uploaded file is larger than the declared {limit} bytes.",
            code="FILE_TOO_LARGE",
        )
    declared = media.content_type or ""
    if _sniff_image_type(await storage.read_prefix(media.storage_key, SNIFF_BYTES)) != declared:
        # Same check as the local upload path (RW-SEC-11): never keep or serve a file
        # whose content is not the declared image type.
        await storage.delete(media.storage_key)
        media.upload_status = UploadStatus.REJECTED
        await session.commit()
        raise UnsupportedMediaTypeError(f"The uploaded file is not a valid {declared} image.")
    media.size_bytes = size
    media.upload_status = UploadStatus.UPLOADED
    await session.commit()
    return media


async def lock_attachable_media(
    session: AsyncSession, media_ids: Sequence[uuid.UUID], user_id: uuid.UUID
) -> list[ReportMedia]:
    """Lock and return media the user may attach to a new report.

    Each id must be a ``report_media`` row uploaded by ``user_id``, fully uploaded
    and not attached to a report yet; otherwise 422 ``INVALID_MEDIA`` (other users'
    media is reported exactly like a missing id).
    """
    if not media_ids:
        return []
    rows = (
        (
            await session.execute(
                select(ReportMedia)
                .where(ReportMedia.id.in_(list(media_ids)))
                .order_by(ReportMedia.id)
                .with_for_update()
            )
        )
        .scalars()
        .all()
    )
    by_id = {media.id: media for media in rows}
    problems: list[dict[str, str]] = []
    result: list[ReportMedia] = []
    for index, media_id in enumerate(media_ids):
        media = by_id.get(media_id)
        if media is None or media.uploaded_by_id != user_id:
            message = "Media not found."
        elif media.report_id is not None:
            message = "Media is already attached to a report."
        elif media.upload_status not in ATTACHABLE_STATUSES:
            message = f"Media upload is not complete (status: {media.upload_status.value})."
        else:
            result.append(media)
            continue
        problems.append(
            {"field": f"body.media_ids.{index}", "message": message, "type": "invalid_media"}
        )
    if problems:
        raise ValidationAppError(
            "One or more media items cannot be attached.", code="INVALID_MEDIA", details=problems
        )
    return result


def attach_media(media: Sequence[ReportMedia], report_id: uuid.UUID) -> None:
    """Link locked media rows to a report (no flush/commit)."""
    for item in media:
        item.report_id = report_id


async def media_out(media: ReportMedia, storage: StorageBackend, settings: Settings) -> MediaOut:
    url: str | None = None
    if media.upload_status in ATTACHABLE_STATUSES:
        # TODO(Sprint 2+): serve ``blurred_key`` publicly once the ML worker writes it.
        url = await storage.create_download_url(
            media.storage_key, settings.download_url_ttl_seconds
        )
    return MediaOut(
        id=media.id,
        media_type=media.media_type,
        content_type=media.content_type,
        size_bytes=media.size_bytes,
        upload_status=media.upload_status,
        url=url,
        created_at=media.created_at,
    )
