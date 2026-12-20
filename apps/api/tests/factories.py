"""Test data helpers shared by every test module.

    from tests.factories import auth_headers, create_user

    async def test_something(client, db_session):
        officer = await create_user(db_session, roles=["authority_officer"])
        response = await client.get("/api/v1/...", headers=auth_headers(officer))

``create_user`` makes sure the system roles/permissions exist (idempotent
``seed_rbac``), so ``user.permission_codes`` reflects the real mapping.
Everything only flushes; the ``db_session`` fixture rolls it back after the test.
"""

from __future__ import annotations

import re
import uuid
from collections.abc import Iterable
from decimal import Decimal
from pathlib import Path

from fastapi import FastAPI
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from rh.core.security import create_access_token, hash_password
from rh.modules.agencies.models import Agency, AgencyMembership, AgencyType, Team
from rh.modules.media.models import ReportMedia, UploadStatus
from rh.modules.media.storage import LocalStorageBackend, get_storage
from rh.modules.reports.models import Report, ReportCategory
from rh.modules.users.models import Role, User
from rh.seed import seed_rbac


async def create_user(
    session: AsyncSession,
    *,
    roles: Iterable[str] = ("citizen",),
    email: str | None = None,
    phone: str | None = None,
    password: str | None = None,
    full_name: str = "Test User",
    is_active: bool = True,
    is_verified: bool = True,
) -> User:
    """Create (flush) a user with the given role codes.

    Without ``email``/``phone`` a unique ``user-<hex>@example.com`` email is used.
    ``password`` is hashed with the real Argon2 hasher (slow-ish; only pass it
    when the test logs in with it).
    """
    await seed_rbac(session)
    role_codes = [str(code) for code in roles]
    found = (
        (
            await session.execute(
                select(Role)
                .where(Role.code.in_(role_codes))
                .execution_options(populate_existing=True)
            )
        )
        .scalars()
        .all()
    )
    missing = set(role_codes) - {role.code for role in found}
    if missing:
        raise ValueError(f"Unknown role codes: {sorted(missing)}")

    if email is None and phone is None:
        email = f"user-{uuid.uuid4().hex[:12]}@example.com"
    user = User(
        email=email.lower() if email else None,
        phone=phone,
        full_name=full_name,
        password_hash=hash_password(password) if password else None,
        is_active=is_active,
        is_verified=is_verified,
        roles=list(found),
    )
    session.add(user)
    await session.flush()
    return user


def access_token_for(user: User, *, mfa: bool | None = None) -> str:
    """A valid access token for ``user`` (``sub`` = user id, ``roles`` claim).

    Like a real sign-in, staff tokens carry ``mfa: true`` (two-step login completed)
    unless ``mfa=False``; citizen tokens do not unless ``mfa=True``.
    """
    claims: dict[str, object] = {"roles": sorted(user.role_codes)}
    if mfa if mfa is not None else user.requires_mfa:
        claims["mfa"] = True
    return create_access_token(user.id, claims)


def auth_headers(user: User) -> dict[str, str]:
    """``{"Authorization": "Bearer <access token>"}`` for ``user``."""
    return {"Authorization": f"Bearer {access_token_for(user)}"}


async def create_category(
    session: AsyncSession, *, code: str | None = None, parent: ReportCategory | None = None
) -> ReportCategory:
    """Create (flush) a report category, optionally as a subtype of ``parent``."""
    category = ReportCategory(
        code=code or f"test-{uuid.uuid4().hex[:8]}",
        name="Test category",
        parent_id=parent.id if parent else None,
    )
    session.add(category)
    await session.flush()
    return category


async def create_report(
    session: AsyncSession,
    *,
    category: ReportCategory | None = None,
    reporter: User | None = None,
    reference: str | None = None,
    latitude: float = 5.6505,
    longitude: float = -0.1962,
    **fields: object,
) -> Report:
    """Create (flush) a report at the given point (defaults to the UG campus)."""
    if category is None:
        category = await create_category(session)
    report = Report(
        reference=reference or f"RW-TEST-{uuid.uuid4().hex[:10].upper()}",
        category_id=category.id,
        reporter_id=reporter.id if reporter else None,
        **fields,
    )
    report.set_location(Decimal(str(latitude)), Decimal(str(longitude)))
    session.add(report)
    await session.flush()
    return report


async def create_agency(
    session: AsyncSession,
    *,
    code: str | None = None,
    team_name: str | None = "Roads",
    is_active: bool = True,
) -> tuple[Agency, Team | None]:
    """Create (flush) an agency and, unless ``team_name`` is None, one of its teams."""
    agency = Agency(
        code=code or f"AG-{uuid.uuid4().hex[:8].upper()}",
        name="Test Agency",
        agency_type=AgencyType.MMDA,
        is_active=is_active,
    )
    session.add(agency)
    await session.flush()
    team = None
    if team_name is not None:
        team = Team(agency_id=agency.id, name=team_name)
        session.add(team)
        await session.flush()
    return agency, team


class FakeSmsSender:
    """Test double for ``rh.modules.auth.sms.SmsSender`` that records every message.

    Install it with ``app.dependency_overrides[get_sms_sender] = lambda: sender``.
    """

    def __init__(self) -> None:
        self.messages: list[tuple[str, str]] = []

    async def send(self, phone: str, message: str) -> None:
        self.messages.append((phone, message))

    def last_code(self, phone: str | None = None) -> str:
        """The 6-digit code in the latest message (to ``phone``, if given)."""
        for to, message in reversed(self.messages):
            if phone is None or to == phone:
                match = re.search(r"\b(\d{6})\b", message)
                if match:
                    return match.group(1)
        raise AssertionError("no OTP message was sent")


# --------------------------------------------------------------------------- reports / media

#: Smallest byte strings that pass the upload magic-byte check.
JPEG_BYTES = b"\xff\xd8\xff\xe0" + b"\x00" * 60 + b"\xff\xd9"
PNG_BYTES = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32


def use_local_storage(app: FastAPI, root: Path) -> LocalStorageBackend:
    """Make ``app`` store uploads under ``root`` (e.g. pytest's ``tmp_path``)."""
    backend = LocalStorageBackend(root, upload_path_template="/api/v1/uploads/{media_id}/content")
    app.dependency_overrides[get_storage] = lambda: backend
    return backend


async def add_membership(
    session: AsyncSession, user: User, agency: Agency, *, is_active: bool = True
) -> AgencyMembership:
    """Make ``user`` a member of ``agency`` (flush)."""
    membership = AgencyMembership(user_id=user.id, agency_id=agency.id, is_active=is_active)
    session.add(membership)
    await session.flush()
    return membership


async def create_media(
    session: AsyncSession,
    *,
    uploaded_by: User | None,
    upload_status: str = "uploaded",
    content_type: str = "image/jpeg",
    report: Report | None = None,
) -> ReportMedia:
    """Create (flush) a ``report_media`` row without touching storage."""
    media_id = uuid.uuid4()
    media = ReportMedia(
        id=media_id,
        uploaded_by_id=uploaded_by.id if uploaded_by else None,
        storage_key=f"reports/test/{media_id}.jpg",
        content_type=content_type,
        size_bytes=len(JPEG_BYTES),
        upload_status=UploadStatus(upload_status),
        report_id=report.id if report else None,
    )
    session.add(media)
    await session.flush()
    return media
