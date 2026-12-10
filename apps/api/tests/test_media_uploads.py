"""Upload flow through the API with the local storage backend."""

from __future__ import annotations

import hashlib
import re
import uuid
from pathlib import Path
from urllib.parse import urlsplit

import pytest
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from rh.modules.media.models import ReportMedia
from rh.modules.media.storage import LocalStorageBackend, S3StorageBackend, get_storage
from rh.seed import seed_categories
from tests.factories import JPEG_BYTES, PNG_BYTES, auth_headers, create_user, use_local_storage

UPLOADS = "/api/v1/uploads"


@pytest.fixture
def storage(app: FastAPI, tmp_path: Path) -> LocalStorageBackend:
    return use_local_storage(app, tmp_path)


async def _register(
    client: AsyncClient,
    headers: dict[str, str],
    *,
    content_type: str = "image/jpeg",
    size: int = len(JPEG_BYTES),
) -> dict[str, object]:
    response = await client.post(
        UPLOADS,
        json={
            "filename": "C:\\photos\\pothole.jpg",
            "content_type": content_type,
            "size_bytes": size,
        },
        headers=headers,
    )
    assert response.status_code == 201, response.text
    return response.json()


def _path(url: str) -> str:
    return urlsplit(url).path


async def test_full_local_flow_upload_then_report(
    client: AsyncClient, db_session: AsyncSession, storage: LocalStorageBackend
) -> None:
    await seed_categories(db_session)
    citizen = await create_user(db_session)
    headers = auth_headers(citizen)

    created = await _register(client, headers)
    media_id = created["media_id"]
    upload = created["upload"]
    assert created["upload_status"] == "pending"
    assert upload["method"] == "PUT"
    assert upload["headers"] == {"Content-Type": "image/jpeg"}
    # Built from PUBLIC_BASE_URL, never from the request Host header (RW-SEC-05).
    assert upload["url"] == f"http://localhost:8000/api/v1/uploads/{media_id}/content"
    assert upload["expires_at"]

    row = await db_session.scalar(select(ReportMedia).where(ReportMedia.id == uuid.UUID(media_id)))
    assert row is not None
    assert re.fullmatch(rf"reports/\d{{4}}/\d{{2}}/{media_id}\.jpg", row.storage_key)
    assert row.original_filename == "pothole.jpg"
    assert row.uploaded_by_id == citizen.id

    put = await client.put(
        _path(upload["url"]), content=JPEG_BYTES, headers={**headers, **upload["headers"]}
    )
    assert put.status_code == 200, put.text
    assert put.json()["upload_status"] == "uploaded"
    assert put.json()["url"] is None
    assert storage.path_for(row.storage_key).read_bytes() == JPEG_BYTES
    await db_session.refresh(row)
    assert row.sha256 == hashlib.sha256(JPEG_BYTES).hexdigest()

    # complete is idempotent once uploaded
    done = await client.post(f"{UPLOADS}/{media_id}/complete", headers=headers)
    assert done.status_code == 200 and done.json()["upload_status"] == "uploaded"

    report = await client.post(
        "/api/v1/reports",
        json={
            "category": "pothole",
            "location": {"latitude": 5.6505, "longitude": -0.1962},
            "media_ids": [media_id],
        },
        headers=headers,
    )
    assert report.status_code == 201, report.text
    assert [m["id"] for m in report.json()["media"]] == [media_id]

    mine = await client.get("/api/v1/reports/me", headers=headers)
    assert mine.json()["items"][0]["media"][0]["content_type"] == "image/jpeg"

    # attached media cannot be uploaded again or reused
    again = await client.put(
        _path(upload["url"]), content=JPEG_BYTES, headers={**headers, **upload["headers"]}
    )
    assert again.status_code == 409
    assert again.json()["error"]["code"] == "UPLOAD_ALREADY_COMPLETED"


@pytest.mark.parametrize(
    ("body", "status", "code"),
    [
        ({"content_type": "image/gif", "size_bytes": 10}, 415, "UNSUPPORTED_MEDIA_TYPE"),
        ({"content_type": "application/pdf", "size_bytes": 10}, 415, "UNSUPPORTED_MEDIA_TYPE"),
        ({"content_type": "image/jpeg", "size_bytes": 10_485_761}, 413, "FILE_TOO_LARGE"),
        ({"content_type": "image/jpeg", "size_bytes": 0}, 422, "VALIDATION_ERROR"),
    ],
)
async def test_register_upload_validation(
    client: AsyncClient,
    db_session: AsyncSession,
    storage: LocalStorageBackend,
    body: dict[str, object],
    status: int,
    code: str,
) -> None:
    citizen = await create_user(db_session)
    response = await client.post(
        UPLOADS, json={"filename": "x.jpg", **body}, headers=auth_headers(citizen)
    )
    assert response.status_code == status
    assert response.json()["error"]["code"] == code


async def test_register_upload_auth(
    client: AsyncClient, db_session: AsyncSession, storage: LocalStorageBackend
) -> None:
    body = {"filename": "x.jpg", "content_type": "image/jpeg", "size_bytes": 10}
    assert (await client.post(UPLOADS, json=body)).status_code == 401
    nobody = await create_user(db_session, roles=[])
    response = await client.post(UPLOADS, json=body, headers=auth_headers(nobody))
    assert response.status_code == 403


async def test_put_content_checks(
    client: AsyncClient, db_session: AsyncSession, storage: LocalStorageBackend
) -> None:
    citizen = await create_user(db_session)
    other = await create_user(db_session)
    headers = auth_headers(citizen)
    created = await _register(client, headers)
    url = f"{UPLOADS}/{created['media_id']}/content"

    wrong_type = await client.put(
        url, content=JPEG_BYTES, headers={**headers, "Content-Type": "image/png"}
    )
    assert wrong_type.status_code == 415

    not_an_image = await client.put(
        url, content=b"x" * len(JPEG_BYTES), headers={**headers, "Content-Type": "image/jpeg"}
    )
    assert not_an_image.status_code == 415

    too_big = await client.put(
        url, content=JPEG_BYTES + b"extra", headers={**headers, "Content-Type": "image/jpeg"}
    )
    assert too_big.status_code == 413
    assert too_big.json()["error"]["code"] == "FILE_TOO_LARGE"

    someone_else = await client.put(
        url, content=JPEG_BYTES, headers={**auth_headers(other), "Content-Type": "image/jpeg"}
    )
    assert someone_else.status_code == 404
    assert someone_else.json()["error"]["code"] == "MEDIA_NOT_FOUND"

    unknown = await client.put(
        f"{UPLOADS}/{uuid.uuid4()}/content",
        content=JPEG_BYTES,
        headers={**headers, "Content-Type": "image/jpeg"},
    )
    assert unknown.status_code == 404

    png = await _register(client, headers, content_type="image/png", size=len(PNG_BYTES))
    ok = await client.put(
        f"{UPLOADS}/{png['media_id']}/content",
        content=PNG_BYTES,
        headers={**headers, "Content-Type": "image/png"},
    )
    assert ok.status_code == 200


async def test_complete_before_upload_is_409(
    client: AsyncClient, db_session: AsyncSession, storage: LocalStorageBackend
) -> None:
    citizen = await create_user(db_session)
    created = await _register(client, auth_headers(citizen))
    response = await client.post(
        f"{UPLOADS}/{created['media_id']}/complete", headers=auth_headers(citizen)
    )
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "UPLOAD_NOT_RECEIVED"


async def test_put_content_disabled_with_s3(
    app: FastAPI, client: AsyncClient, db_session: AsyncSession
) -> None:
    import boto3

    client_s3 = boto3.client(
        "s3",
        region_name="us-east-1",
        aws_access_key_id="test",
        aws_secret_access_key="test",
    )
    app.dependency_overrides[get_storage] = lambda: S3StorageBackend("b", client=client_s3)
    citizen = await create_user(db_session)
    response = await client.put(
        f"{UPLOADS}/{uuid.uuid4()}/content",
        content=JPEG_BYTES,
        headers={**auth_headers(citizen), "Content-Type": "image/jpeg"},
    )
    assert response.status_code == 404
