"""Report media: photos/videos stored in object storage (S3/MinIO).

Upload flow (built by the reports/media service): the client asks for an upload
slot -> a ``ReportMedia`` row is created with ``upload_status=pending`` and a
presigned URL for ``storage_key`` -> the client uploads -> the API confirms
(``uploaded``) -> the ML worker processes it (``processing``), writes the
privacy-blurred copy (``blurred_key``) and thumbnail (``thumbnail_key``) and marks
it ``ready`` (or ``rejected``/``failed``). ``report_id`` may be NULL while an upload
is registered before its report is submitted.
"""

from __future__ import annotations

import uuid
from enum import StrEnum
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, CheckConstraint, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from rh.core.db import Base, TimestampMixin, UUIDPrimaryKeyMixin, pg_enum
from rh.modules.users.models import User

if TYPE_CHECKING:
    from rh.modules.reports.models import Report


class MediaType(StrEnum):
    IMAGE = "image"
    VIDEO = "video"


class UploadStatus(StrEnum):
    PENDING = "pending"
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    READY = "ready"
    REJECTED = "rejected"
    FAILED = "failed"


class ReportMedia(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "report_media"
    __table_args__ = (
        CheckConstraint("size_bytes IS NULL OR size_bytes >= 0", name="size_non_negative"),
        CheckConstraint("width IS NULL OR width > 0", name="width_positive"),
        CheckConstraint("height IS NULL OR height > 0", name="height_positive"),
    )

    report_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("reports.id", ondelete="CASCADE"), index=True
    )
    uploaded_by_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), index=True
    )
    media_type: Mapped[MediaType] = mapped_column(
        pg_enum(MediaType, "media_type"),
        default=MediaType.IMAGE,
        server_default=MediaType.IMAGE.value,
    )
    storage_key: Mapped[str] = mapped_column(String(512), unique=True)
    original_filename: Mapped[str | None] = mapped_column(String(255))
    content_type: Mapped[str | None] = mapped_column(String(100))
    size_bytes: Mapped[int | None] = mapped_column(BigInteger)
    sha256: Mapped[str | None] = mapped_column(String(64), index=True)
    width: Mapped[int | None] = mapped_column(Integer)
    height: Mapped[int | None] = mapped_column(Integer)
    upload_status: Mapped[UploadStatus] = mapped_column(
        pg_enum(UploadStatus, "upload_status"),
        default=UploadStatus.PENDING,
        server_default=UploadStatus.PENDING.value,
        index=True,
    )
    blurred_key: Mapped[str | None] = mapped_column(String(512))
    thumbnail_key: Mapped[str | None] = mapped_column(String(512))

    report: Mapped[Report | None] = relationship(back_populates="media")
    uploaded_by: Mapped[User | None] = relationship()
