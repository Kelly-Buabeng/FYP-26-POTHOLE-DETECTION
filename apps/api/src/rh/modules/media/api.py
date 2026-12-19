"""Media upload endpoints (report photos).

* ``POST /api/v1/uploads``                     - register an upload, get an upload URL.
* ``PUT  /api/v1/uploads/{media_id}/content``  - upload the bytes (local backend only).
* ``POST /api/v1/uploads/{media_id}/complete`` - confirm a direct-to-storage upload.

Error codes: ``UNSUPPORTED_MEDIA_TYPE`` (415), ``FILE_TOO_LARGE`` (413),
``MEDIA_NOT_FOUND`` (404), ``UPLOAD_ALREADY_COMPLETED`` / ``UPLOAD_EXPIRED`` /
``UPLOAD_NOT_RECEIVED`` (409), ``EMPTY_FILE`` (422). See ``docs/api/REPORTS.md``.
"""

from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Request
from fastapi import status as http_status

from rh.core.config import Settings, get_settings
from rh.core.db import SessionDep
from rh.core.errors import NotFoundError, PayloadTooLargeError
from rh.core.ratelimit import RateLimiterDep, enforce
from rh.core.schemas import ErrorResponse
from rh.modules.auth.dependencies import CurrentUser, require_permissions
from rh.modules.media import service
from rh.modules.media.schemas import MediaOut, UploadCreate, UploadOut, UploadTargetOut
from rh.modules.media.storage import LocalStorageBackend, StorageDep
from rh.modules.users.models import User
from rh.modules.users.rbac import PermissionCode

router = APIRouter(prefix="/uploads", tags=["media"])

SettingsDep = Annotated[Settings, Depends(get_settings)]
ReporterUser = Annotated[User, Depends(require_permissions(PermissionCode.REPORTS_CREATE))]


def _err(description: str) -> dict[str, object]:
    return {"model": ErrorResponse, "description": description}


@router.post(
    "",
    response_model=UploadOut,
    status_code=http_status.HTTP_201_CREATED,
    summary="Register a photo upload",
    responses={
        401: _err("Not authenticated."),
        403: _err("Missing `reports:create`."),
        413: _err("`FILE_TOO_LARGE`."),
        415: _err("`UNSUPPORTED_MEDIA_TYPE`."),
        429: _err("`RATE_LIMITED` (`RATE_LIMIT_UPLOADS_USER`) - see `Retry-After`."),
    },
)
async def create_upload(
    data: UploadCreate,
    user: ReporterUser,
    session: SessionDep,
    storage: StorageDep,
    settings: SettingsDep,
    limiter: RateLimiterDep,
) -> UploadOut:
    """Creates a pending media item and returns where to upload the file.

    Upload the raw bytes with `upload.method` to `upload.url`, sending `upload.headers`
    (with the local development backend also send your `Authorization` header). Then,
    for S3 storage, call `POST /uploads/{media_id}/complete`. Pass `media_id` in
    `media_ids` when creating the report.
    """
    await enforce(limiter, "uploads:user", str(user.id), settings.rate_limit_uploads_user)
    media, target = await service.create_upload(
        session, user_id=user.id, data=data, storage=storage, settings=settings
    )
    url = target.url
    if url.startswith("/"):
        # Never derive it from the request's Host header: the client sends the file and
        # its bearer token to this URL (RW-SEC-05).
        url = settings.public_base_url + url
    return UploadOut(
        media_id=media.id,
        upload_status=media.upload_status,
        upload=UploadTargetOut(
            url=url,
            method=target.method,
            headers=target.headers,
            fields=target.fields,
            expires_at=target.expires_at,
        ),
    )


async def _read_body(request: Request, limit: int) -> bytes:
    chunks: list[bytes] = []
    received = 0
    async for chunk in request.stream():
        received += len(chunk)
        if received > limit:
            raise PayloadTooLargeError(
                f"The file is larger than the allowed {limit} bytes.", code="FILE_TOO_LARGE"
            )
        chunks.append(chunk)
    return b"".join(chunks)


@router.put(
    "/{media_id}/content",
    response_model=MediaOut,
    summary="Upload file bytes (local storage backend only)",
    responses={
        401: _err("Not authenticated."),
        404: _err("`MEDIA_NOT_FOUND`, or the server does not use local storage."),
        409: _err("`UPLOAD_ALREADY_COMPLETED` / `UPLOAD_EXPIRED`."),
        413: _err("`FILE_TOO_LARGE`."),
        415: _err("`UNSUPPORTED_MEDIA_TYPE` (Content-Type differs from the declared one)."),
    },
)
async def upload_content(
    media_id: uuid.UUID,
    request: Request,
    user: CurrentUser,
    session: SessionDep,
    storage: StorageDep,
    settings: SettingsDep,
) -> MediaOut:
    """Raw request body = the file. Only enabled when `STORAGE_BACKEND=local`."""
    if not isinstance(storage, LocalStorageBackend):
        raise NotFoundError("Not found.")
    media = await service.get_own_media(session, media_id, user.id, for_update=True)
    limit = min(media.size_bytes or settings.max_upload_bytes, settings.max_upload_bytes)
    data = await _read_body(request, limit)
    media = await service.store_local_content(
        session,
        media=media,
        data=data,
        content_type=request.headers.get("content-type"),
        storage=storage,
        settings=settings,
    )
    return await service.media_out(media, storage, settings)


@router.post(
    "/{media_id}/complete",
    response_model=MediaOut,
    summary="Confirm an upload",
    responses={
        401: _err("Not authenticated."),
        404: _err("`MEDIA_NOT_FOUND`."),
        409: _err("`UPLOAD_NOT_RECEIVED`: nothing has been uploaded to the URL yet."),
        413: _err("`FILE_TOO_LARGE`: the stored file exceeds the declared size."),
        415: _err("`UNSUPPORTED_MEDIA_TYPE`: the stored file is not the declared image type."),
    },
)
async def complete_upload(
    media_id: uuid.UUID,
    user: CurrentUser,
    session: SessionDep,
    storage: StorageDep,
    settings: SettingsDep,
) -> MediaOut:
    """Checks the file is in storage (size and image magic bytes) and marks the media
    `uploaded` (idempotent). A file that fails the checks is deleted and the media
    becomes `rejected`."""
    media = await service.get_own_media(session, media_id, user.id, for_update=True)
    media = await service.complete_upload(session, media=media, storage=storage, settings=settings)
    return await service.media_out(media, storage, settings)
