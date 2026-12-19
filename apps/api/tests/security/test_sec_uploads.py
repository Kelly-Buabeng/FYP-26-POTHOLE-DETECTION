"""RW-SEC-05 (Host-header injection in upload URLs), RW-SEC-11 (S3 uploads were not
content-checked) and guard tests for object-level access to uploads."""

from __future__ import annotations

import io
import uuid
from pathlib import Path
from urllib.parse import urlsplit

import boto3
import pytest
from botocore.response import StreamingBody
from botocore.stub import Stubber
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from rh.core.config import get_settings
from rh.modules.media.models import ReportMedia
from rh.modules.media.storage import LocalStorageBackend, S3StorageBackend, get_storage
from rh.seed import seed_categories
from tests.factories import JPEG_BYTES, auth_headers, create_user, use_local_storage

BUCKET = "roadwatch-media"
UPLOADS = "/api/v1/uploads"


def _s3_client():  # type: ignore[no-untyped-def]
    from botocore.config import Config

    return boto3.client(
        "s3",
        region_name="af-south-1",
        aws_access_key_id="AKIDEXAMPLE",
        aws_secret_access_key="dummy-secret",
        config=Config(signature_version="s3v4", s3={"addressing_style": "path"}),
    )


def _body(data: bytes) -> StreamingBody:
    return StreamingBody(io.BytesIO(data), len(data))


async def _register(client: AsyncClient, headers: dict[str, str], size: int = 100) -> str:
    response = await client.post(
        UPLOADS,
        json={"filename": "p.jpg", "content_type": "image/jpeg", "size_bytes": size},
        headers=headers,
    )
    assert response.status_code == 201, response.text
    return response.json()["media_id"]


@pytest.fixture
def storage(app: FastAPI, tmp_path: Path) -> LocalStorageBackend:
    return use_local_storage(app, tmp_path)


# ----------------------------------------------------------------------------- RW-SEC-05


async def test_upload_url_ignores_spoofed_host_header(
    client: AsyncClient, db_session: AsyncSession, storage: LocalStorageBackend
) -> None:
    """The client PUTs the photo *and its bearer token* to upload.url, so that URL must
    never come from an attacker-controlled Host header."""
    citizen = await create_user(db_session)
    response = await client.post(
        UPLOADS,
        json={"filename": "p.jpg", "content_type": "image/jpeg", "size_bytes": 100},
        headers={**auth_headers(citizen), "Host": "evil.example", "X-Forwarded-Host": "evil.x"},
    )
    assert response.status_code == 201, response.text
    url = response.json()["upload"]["url"]
    assert "evil" not in url
    base = get_settings().public_base_url
    assert url == f"{base}/api/v1/uploads/{response.json()['media_id']}/content"


# ----------------------------------------------------------------------------- RW-SEC-11


async def test_s3_complete_rejects_content_that_is_not_the_declared_image(
    app: FastAPI, client: AsyncClient, db_session: AsyncSession
) -> None:
    s3_client = _s3_client()
    app.dependency_overrides[get_storage] = lambda: S3StorageBackend(BUCKET, client=s3_client)
    citizen = await create_user(db_session)
    headers = auth_headers(citizen)
    media_id = await _register(client, headers)
    row = await db_session.scalar(select(ReportMedia).where(ReportMedia.id == uuid.UUID(media_id)))
    assert row is not None
    key = row.storage_key

    html = b"<html><script>alert(document.domain)</script></html>"[:100]
    with Stubber(s3_client) as stub:
        stub.add_response(
            "head_object", {"ContentLength": len(html)}, {"Bucket": BUCKET, "Key": key}
        )
        stub.add_response(
            "get_object",
            {"Body": _body(html[:32])},
            {"Bucket": BUCKET, "Key": key, "Range": "bytes=0-31"},
        )
        stub.add_response("delete_object", {}, {"Bucket": BUCKET, "Key": key})
        response = await client.post(f"{UPLOADS}/{media_id}/complete", headers=headers)
        stub.assert_no_pending_responses()
    assert response.status_code == 415, response.text
    await db_session.refresh(row)
    assert row.upload_status.value == "rejected"


async def test_s3_complete_accepts_real_jpeg(
    app: FastAPI, client: AsyncClient, db_session: AsyncSession
) -> None:
    s3_client = _s3_client()
    app.dependency_overrides[get_storage] = lambda: S3StorageBackend(BUCKET, client=s3_client)
    citizen = await create_user(db_session)
    headers = auth_headers(citizen)
    media_id = await _register(client, headers, size=len(JPEG_BYTES))
    row = await db_session.scalar(select(ReportMedia).where(ReportMedia.id == uuid.UUID(media_id)))
    assert row is not None
    with Stubber(s3_client) as stub:
        stub.add_response(
            "head_object",
            {"ContentLength": len(JPEG_BYTES)},
            {"Bucket": BUCKET, "Key": row.storage_key},
        )
        stub.add_response(
            "get_object",
            {"Body": _body(JPEG_BYTES[:32])},
            {"Bucket": BUCKET, "Key": row.storage_key, "Range": "bytes=0-31"},
        )
        response = await client.post(f"{UPLOADS}/{media_id}/complete", headers=headers)
    assert response.status_code == 200, response.text
    assert response.json()["upload_status"] == "uploaded"


# ----------------------------------------------------------------------------- BOLA guards


async def test_other_users_cannot_touch_an_upload(
    client: AsyncClient, db_session: AsyncSession, storage: LocalStorageBackend
) -> None:
    owner = await create_user(db_session)
    intruder = await create_user(db_session)
    media_id = await _register(client, auth_headers(owner), size=len(JPEG_BYTES))
    path = urlsplit(f"{UPLOADS}/{media_id}/content").path

    put = await client.put(
        path,
        content=JPEG_BYTES,
        headers={**auth_headers(intruder), "Content-Type": "image/jpeg"},
    )
    complete = await client.post(f"{UPLOADS}/{media_id}/complete", headers=auth_headers(intruder))
    unknown = await client.post(
        f"{UPLOADS}/{uuid.uuid4()}/complete", headers=auth_headers(intruder)
    )
    # Same answer as for a non-existent id: existence is not revealed.
    assert put.status_code == complete.status_code == unknown.status_code == 404
    assert put.json()["error"]["code"] == unknown.json()["error"]["code"] == "MEDIA_NOT_FOUND"

    # The owner's upload is untouched.
    ok = await client.put(
        path, content=JPEG_BYTES, headers={**auth_headers(owner), "Content-Type": "image/jpeg"}
    )
    assert ok.status_code == 200, ok.text


async def test_cannot_attach_another_users_media(
    client: AsyncClient, db_session: AsyncSession, storage: LocalStorageBackend
) -> None:
    await seed_categories(db_session)
    owner = await create_user(db_session)
    intruder = await create_user(db_session)
    media_id = await _register(client, auth_headers(owner), size=len(JPEG_BYTES))
    await client.put(
        f"{UPLOADS}/{media_id}/content",
        content=JPEG_BYTES,
        headers={**auth_headers(owner), "Content-Type": "image/jpeg"},
    )
    response = await client.post(
        "/api/v1/reports",
        json={
            "category": "pothole",
            "location": {"latitude": 5.65, "longitude": -0.19},
            "media_ids": [media_id],
        },
        headers=auth_headers(intruder),
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "INVALID_MEDIA"


async def test_upload_streaming_put_is_bounded_by_declared_size(
    client: AsyncClient, db_session: AsyncSession, storage: LocalStorageBackend
) -> None:
    citizen = await create_user(db_session)
    media_id = await _register(client, auth_headers(citizen), size=len(JPEG_BYTES))
    response = await client.put(
        f"{UPLOADS}/{media_id}/content",
        content=JPEG_BYTES + b"\x00" * 10_000,
        headers={**auth_headers(citizen), "Content-Type": "image/jpeg"},
    )
    assert response.status_code == 413
