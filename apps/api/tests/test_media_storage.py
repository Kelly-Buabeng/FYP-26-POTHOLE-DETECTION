"""Storage backends (no network: presigning is offline, S3 calls are stubbed)."""

from __future__ import annotations

import base64
import io
import json
import re
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import boto3
import pytest
from botocore.response import StreamingBody
from botocore.stub import Stubber
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from rh.core.config import Settings
from rh.modules.media.models import ReportMedia
from rh.modules.media.storage import (
    LocalStorageBackend,
    S3StorageBackend,
    StorageBackend,
    build_storage,
    get_storage,
)
from tests.factories import auth_headers, create_user

BUCKET = "roadwatch-media"


def _s3_client(endpoint_url: str | None = None):  # type: ignore[no-untyped-def]
    from botocore.config import Config

    return boto3.client(
        "s3",
        region_name="af-south-1",
        endpoint_url=endpoint_url,
        aws_access_key_id="AKIDEXAMPLE",
        aws_secret_access_key="dummy-secret",
        config=Config(signature_version="s3v4", s3={"addressing_style": "path"}),
    )


async def test_s3_presigned_post_policy_enforces_size_and_type() -> None:
    # D-04: the store itself must refuse larger files and other content types.
    backend = S3StorageBackend(BUCKET, client=_s3_client("https://minio.example.test"))
    key = f"reports/2026/12/{uuid.uuid4()}.jpg"

    target = await backend.create_upload(key, "image/jpeg", 1000, 600)

    assert target.method == "POST"
    assert target.url == f"https://minio.example.test/{BUCKET}"
    assert target.headers == {}
    assert target.fields is not None
    assert target.fields["key"] == key
    assert target.fields["Content-Type"] == "image/jpeg"
    assert {"policy", "x-amz-signature", "x-amz-credential"} <= set(target.fields)
    policy = json.loads(base64.b64decode(target.fields["policy"]))
    assert ["content-length-range", 1, 1000] in policy["conditions"]
    assert {"Content-Type": "image/jpeg"} in policy["conditions"]
    assert {"key": key} in policy["conditions"]
    assert {"bucket": BUCKET} in policy["conditions"]
    expires = datetime.fromisoformat(policy["expiration"].replace("Z", "+00:00"))
    assert timedelta(seconds=590) < expires - datetime.now(UTC) <= timedelta(seconds=601)


def test_unknown_upload_method_is_refused() -> None:
    with pytest.raises(ValueError):
        S3StorageBackend(BUCKET, client=_s3_client(), upload_method="get")


async def test_s3_presigned_put_has_key_and_signature() -> None:
    backend = S3StorageBackend(
        BUCKET, client=_s3_client("https://minio.example.test"), upload_method="put"
    )
    key = f"reports/2026/12/{uuid.uuid4()}.jpg"

    target = await backend.create_upload(key, "image/jpeg", 1000, 600)

    parts = urlsplit(target.url)
    assert parts.netloc == "minio.example.test"
    assert parts.path == f"/{BUCKET}/{key}"
    query = parse_qs(parts.query)
    assert query["X-Amz-Expires"] == ["600"]
    assert "X-Amz-Signature" in query
    assert "content-type" in query["X-Amz-SignedHeaders"][0]
    assert target.method == "PUT"
    assert target.headers == {"Content-Type": "image/jpeg"}
    assert target.fields is None

    download = await backend.create_download_url(key, 300)
    assert download is not None and f"/{BUCKET}/{key}" in download


async def test_s3_object_size_and_exists_with_stubbed_head() -> None:
    client = _s3_client()
    backend = S3StorageBackend(BUCKET, client=client)
    with Stubber(client) as stub:
        stub.add_response("head_object", {"ContentLength": 1234}, {"Bucket": BUCKET, "Key": "a"})
        stub.add_client_error("head_object", service_error_code="404", http_status_code=404)
        assert await backend.object_size("a") == 1234
        assert await backend.exists("missing") is False


def test_build_storage_from_settings(tmp_path: Path) -> None:
    local = build_storage(Settings(storage_backend="local", storage_local_dir=str(tmp_path)))
    assert isinstance(local, LocalStorageBackend)
    assert isinstance(local, StorageBackend)
    s3 = build_storage(
        Settings(
            storage_backend="s3",
            storage_bucket=BUCKET,
            storage_region="af-south-1",
            storage_endpoint_url="https://r2.example.test",
        )
    )
    assert isinstance(s3, S3StorageBackend)
    assert s3.bucket == BUCKET
    assert s3.upload_method == "post"
    r2 = build_storage(
        Settings(storage_backend="s3", storage_bucket="r2-bucket", storage_upload_method="put")
    )
    assert isinstance(r2, S3StorageBackend) and r2.upload_method == "put"
    with pytest.raises(ValueError, match="STORAGE_BUCKET"):
        Settings(storage_backend="s3")


def test_allowed_types_setting_parses_lists() -> None:
    settings = Settings(allowed_upload_content_types="image/JPEG, image/png")
    assert settings.allowed_upload_content_types == ["image/jpeg", "image/png"]


async def test_local_backend_rejects_path_traversal(tmp_path: Path) -> None:
    backend = LocalStorageBackend(tmp_path / "store", upload_path_template="/u/{media_id}")
    with pytest.raises(ValueError):
        backend.path_for("../outside.jpg")
    key = f"reports/2026/12/{uuid.uuid4()}.jpg"
    await backend.write(key, b"data")
    assert await backend.object_size(key) == 4
    assert (tmp_path / "store" / ".gitignore").exists()
    await backend.delete(key)
    assert await backend.exists(key) is False


async def test_api_upload_with_s3_backend(
    app: FastAPI, client: AsyncClient, db_session: AsyncSession
) -> None:
    s3_client = _s3_client()
    backend = S3StorageBackend(BUCKET, client=s3_client)
    app.dependency_overrides[get_storage] = lambda: backend
    citizen = await create_user(db_session)
    headers = auth_headers(citizen)

    response = await client.post(
        "/api/v1/uploads",
        json={"filename": "p.webp", "content_type": "image/webp", "size_bytes": 2048},
        headers=headers,
    )

    assert response.status_code == 201, response.text
    body = response.json()
    media_id = body["media_id"]
    upload = body["upload"]
    assert upload["method"] == "POST"
    assert urlsplit(upload["url"]).path == f"/{BUCKET}"
    assert re.fullmatch(rf"reports/\d{{4}}/\d{{2}}/{media_id}\.webp", upload["fields"]["key"])
    assert upload["fields"]["Content-Type"] == "image/webp"
    policy = json.loads(base64.b64decode(upload["fields"]["policy"]))
    assert ["content-length-range", 1, 2048] in policy["conditions"]  # the declared size

    row = await db_session.scalar(select(ReportMedia).where(ReportMedia.id == uuid.UUID(media_id)))
    assert row is not None
    key = row.storage_key

    # Client POSTs straight to S3 (not simulated), then confirms; head_object is stubbed.
    with Stubber(s3_client) as stub:
        stub.add_response("head_object", {"ContentLength": 2048}, {"Bucket": BUCKET, "Key": key})
        # Magic-byte check of the stored object (RW-SEC-11).
        webp = b"RIFF\x00\x08\x00\x00WEBPVP8 " + b"\x00" * 16
        stub.add_response(
            "get_object",
            {"Body": StreamingBody(io.BytesIO(webp), len(webp))},
            {"Bucket": BUCKET, "Key": key, "Range": "bytes=0-31"},
        )
        done = await client.post(f"/api/v1/uploads/{media_id}/complete", headers=headers)
    assert done.status_code == 200, done.text
    assert done.json()["upload_status"] == "uploaded"
    assert done.json()["url"].startswith(f"https://s3.af-south-1.amazonaws.com/{BUCKET}/{key}")


async def test_api_complete_rejects_oversized_s3_object(
    app: FastAPI, client: AsyncClient, db_session: AsyncSession
) -> None:
    s3_client = _s3_client()
    app.dependency_overrides[get_storage] = lambda: S3StorageBackend(BUCKET, client=s3_client)
    citizen = await create_user(db_session)
    headers = auth_headers(citizen)
    body = (
        await client.post(
            "/api/v1/uploads",
            json={"filename": "p.jpg", "content_type": "image/jpeg", "size_bytes": 100},
            headers=headers,
        )
    ).json()
    row = await db_session.scalar(
        select(ReportMedia).where(ReportMedia.id == uuid.UUID(body["media_id"]))
    )
    assert row is not None

    with Stubber(s3_client) as stub:
        stub.add_response(
            "head_object", {"ContentLength": 5000}, {"Bucket": BUCKET, "Key": row.storage_key}
        )
        stub.add_response("delete_object", {}, {"Bucket": BUCKET, "Key": row.storage_key})
        response = await client.post(
            f"/api/v1/uploads/{body['media_id']}/complete", headers=headers
        )
    assert response.status_code == 413
    await db_session.refresh(row)
    assert row.upload_status.value == "rejected"
