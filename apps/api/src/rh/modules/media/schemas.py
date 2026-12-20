"""Media request/response schemas."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import Field

from rh.core.schemas import APIModel, RequestModel
from rh.modules.media.models import MediaType, UploadStatus


class UploadCreate(RequestModel):
    """Register an upload slot for one photo before submitting the report."""

    filename: str = Field(
        min_length=1, max_length=255, description="Original file name (informational only)."
    )
    content_type: str = Field(
        min_length=1,
        max_length=100,
        description="MIME type of the file: `image/jpeg`, `image/png` or `image/webp`.",
    )
    size_bytes: int = Field(gt=0, description="Exact size of the file in bytes (max 10 MiB).")


class UploadTargetOut(APIModel):
    """How to upload the file.

    * `method: "POST"` (S3 storage): send a `multipart/form-data` request to `url` with
      every entry of `fields` as a form field, then the file as the **last** field,
      named `file`. The store refuses files larger than the declared `size_bytes`.
    * `method: "PUT"` (development storage, or S3 stores without POST): send the raw
      bytes as the body with `headers`.
    """

    url: str = Field(description="Upload to this URL.")
    method: str = Field(description="`POST` (form upload) or `PUT` (raw body).")
    headers: dict[str, str] = Field(
        description="Headers to send with the upload exactly as given (e.g. `Content-Type`)."
    )
    fields: dict[str, str] | None = Field(
        default=None,
        description="Form fields for `POST` uploads (send them before the file); `null` for `PUT`.",
    )
    expires_at: datetime = Field(description="The URL stops working after this time.")


class UploadOut(APIModel):
    media_id: uuid.UUID
    upload_status: UploadStatus
    upload: UploadTargetOut


class MediaOut(APIModel):
    """A photo/video attached to (or uploaded for) a report."""

    id: uuid.UUID
    media_type: MediaType
    content_type: str | None
    size_bytes: int | None
    upload_status: UploadStatus
    url: str | None = Field(
        default=None,
        description=(
            "Short-lived download URL (S3 presigned GET). `null` while the file is not "
            "uploaded yet and with the local development storage backend."
        ),
    )
    created_at: datetime
