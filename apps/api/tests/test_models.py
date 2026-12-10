"""Database operations on the Sprint 1 schema (constraints, cascades, geography)."""

from __future__ import annotations

from decimal import Decimal

import pytest
from geoalchemy2 import Geometry
from sqlalchemy import cast, func, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from rh.modules.agencies.models import Agency, AgencyMembership, AgencyType, Team
from rh.modules.audit.models import AuditLog
from rh.modules.audit.service import record_audit
from rh.modules.media.models import MediaType, ReportMedia, UploadStatus
from rh.modules.reports.models import (
    Report,
    ReportStatus,
    ReportStatusHistory,
    report_reference_seq,
)
from rh.modules.users.models import User
from tests.factories import create_category, create_report, create_user


async def _expect_integrity_error(session: AsyncSession, obj: object, constraint: str) -> None:
    """Flush ``obj`` inside a savepoint and assert it violates ``constraint``."""
    with pytest.raises(IntegrityError) as excinfo:
        async with session.begin_nested():
            session.add(obj)
            await session.flush()
    assert constraint in str(excinfo.value)


async def test_report_geography_round_trip(db_session: AsyncSession) -> None:
    reporter = await create_user(db_session)
    report = await create_report(
        db_session, reporter=reporter, latitude=5.650512, longitude=-0.1962
    )

    row = (
        await db_session.execute(
            select(
                func.ST_Y(cast(Report.location, Geometry)),
                func.ST_X(cast(Report.location, Geometry)),
                func.ST_SRID(Report.location),
                Report.latitude,
                Report.longitude,
                Report.status,
                Report.submitted_at,
            ).where(Report.id == report.id)
        )
    ).one()
    lat, lng, srid, latitude, longitude, status, submitted_at = row
    assert lat == pytest.approx(5.650512)
    assert lng == pytest.approx(-0.1962)
    assert srid == 4326
    assert latitude == Decimal("5.650512")
    assert longitude == Decimal("-0.196200")
    assert status is ReportStatus.SUBMITTED
    assert submitted_at is not None


async def test_report_spatial_query_with_dwithin(db_session: AsyncSession) -> None:
    category = await create_category(db_session)
    near = await create_report(db_session, category=category, latitude=5.6505, longitude=-0.1962)
    await create_report(db_session, category=category, latitude=5.7000, longitude=-0.1962)

    point = func.ST_GeogFromText("SRID=4326;POINT(-0.19625 5.65055)")
    ids = (
        (
            await db_session.execute(
                select(Report.id).where(
                    Report.category_id == category.id,
                    func.ST_DWithin(Report.location, point, 15),
                )
            )
        )
        .scalars()
        .all()
    )
    assert ids == [near.id]


async def test_report_coordinate_check_constraint(db_session: AsyncSession) -> None:
    category = await create_category(db_session)
    report = Report(reference="RW-TEST-BADLAT", category_id=category.id)
    report.set_location(91, 0)
    await _expect_integrity_error(db_session, report, "ck_reports_latitude_range")


async def test_duplicate_report_reference_rejected(db_session: AsyncSession) -> None:
    category = await create_category(db_session)
    await create_report(db_session, category=category, reference="RW-2026-000001")
    duplicate = Report(reference="RW-2026-000001", category_id=category.id)
    duplicate.set_location(5.6, -0.2)
    await _expect_integrity_error(db_session, duplicate, "uq_reports_reference")


async def test_duplicate_client_request_id_per_reporter_rejected(db_session: AsyncSession) -> None:
    reporter = await create_user(db_session)
    category = await create_category(db_session)
    await create_report(
        db_session, category=category, reporter=reporter, client_request_id="retry-1"
    )
    duplicate = Report(
        reference="RW-TEST-RETRY",
        category_id=category.id,
        reporter_id=reporter.id,
        client_request_id="retry-1",
    )
    duplicate.set_location(5.6, -0.2)
    await _expect_integrity_error(db_session, duplicate, "uq_reports_reporter_id_client_request_id")


async def test_subcategory_must_belong_to_category(db_session: AsyncSession) -> None:
    pothole = await create_category(db_session, code="t-pothole")
    large = await create_category(db_session, code="t-pothole.large", parent=pothole)
    flooding = await create_category(db_session, code="t-flooding")

    ok = await create_report(db_session, category=pothole, subcategory_id=large.id)
    assert ok.subcategory_id == large.id

    bad = Report(reference="RW-TEST-SUBCAT", category_id=flooding.id, subcategory_id=large.id)
    bad.set_location(5.6, -0.2)
    await _expect_integrity_error(db_session, bad, "fk_reports_subcategory_id_report_categories")


async def test_duplicate_user_email_rejected(db_session: AsyncSession) -> None:
    await create_user(db_session, email="dup@example.com")
    await _expect_integrity_error(db_session, User(email="dup@example.com"), "uq_users_email")


async def test_user_requires_email_or_phone(db_session: AsyncSession) -> None:
    await _expect_integrity_error(db_session, User(full_name="Nobody"), "ck_users_email_or_phone")


async def test_user_email_must_be_lowercase_and_phone_e164(db_session: AsyncSession) -> None:
    await _expect_integrity_error(
        db_session, User(email="Mixed@Example.com"), "ck_users_email_lowercase"
    )
    await _expect_integrity_error(db_session, User(phone="0241234567"), "ck_users_phone_e164")
    user = await create_user(db_session, phone="+233241234567")
    assert user.phone == "+233241234567"


async def _agency(session: AsyncSession, code: str) -> Agency:
    agency = Agency(name=f"Agency {code}", code=code, agency_type=AgencyType.MMDA)
    session.add(agency)
    await session.flush()
    return agency


async def test_membership_team_must_belong_to_same_agency(db_session: AsyncSession) -> None:
    officer = await create_user(db_session, roles=["authority_officer"])
    agency_a = await _agency(db_session, "T-A")
    agency_b = await _agency(db_session, "T-B")
    team_b = Team(agency_id=agency_b.id, name="Roads")
    db_session.add(team_b)
    await db_session.flush()

    bad = AgencyMembership(user_id=officer.id, agency_id=agency_a.id, team_id=team_b.id)
    await _expect_integrity_error(db_session, bad, "fk_agency_memberships_team_id_teams")

    good = AgencyMembership(user_id=officer.id, agency_id=agency_b.id, team_id=team_b.id)
    db_session.add(good)
    await db_session.flush()
    await db_session.refresh(good, ["team"])
    assert good.team is not None
    assert good.team.name == "Roads"


async def test_deleting_agency_cascades_to_teams_and_memberships(
    db_session: AsyncSession,
) -> None:
    officer = await create_user(db_session, roles=["authority_officer"])
    agency = await _agency(db_session, "T-DEL")
    team = Team(agency_id=agency.id, name="Roads")
    db_session.add(team)
    await db_session.flush()
    db_session.add(AgencyMembership(user_id=officer.id, agency_id=agency.id, team_id=team.id))
    await db_session.flush()

    await db_session.execute(text("DELETE FROM agencies WHERE id = :id"), {"id": agency.id})
    remaining = await db_session.scalar(
        text("SELECT count(*) FROM agency_memberships WHERE agency_id = :id"), {"id": agency.id}
    )
    assert remaining == 0
    assert (
        await db_session.scalar(
            text("SELECT count(*) FROM teams WHERE agency_id = :id"), {"id": agency.id}
        )
        == 0
    )


async def test_report_delete_cascades_to_history_and_media(db_session: AsyncSession) -> None:
    reporter = await create_user(db_session)
    report = await create_report(db_session, reporter=reporter)
    db_session.add_all(
        [
            ReportStatusHistory(
                report_id=report.id,
                from_status=None,
                to_status=ReportStatus.SUBMITTED,
                changed_by_id=reporter.id,
            ),
            ReportMedia(
                report_id=report.id,
                uploaded_by_id=reporter.id,
                media_type=MediaType.IMAGE,
                storage_key=f"reports/{report.id}/photo.jpg",
                content_type="image/jpeg",
                size_bytes=1024,
            ),
        ]
    )
    await db_session.flush()

    await db_session.execute(text("DELETE FROM reports WHERE id = :id"), {"id": report.id})
    history = await db_session.scalar(
        text("SELECT count(*) FROM report_status_history WHERE report_id = :id"),
        {"id": report.id},
    )
    media = await db_session.scalar(
        text("SELECT count(*) FROM report_media WHERE report_id = :id"), {"id": report.id}
    )
    assert history == 0
    assert media == 0


async def test_media_can_exist_before_report(db_session: AsyncSession) -> None:
    uploader = await create_user(db_session)
    media = ReportMedia(uploaded_by_id=uploader.id, storage_key="uploads/pending/abc.jpg")
    db_session.add(media)
    await db_session.flush()
    assert media.report_id is None
    assert media.upload_status is UploadStatus.PENDING
    assert media.media_type is MediaType.IMAGE


async def test_deleting_reporter_sets_report_reporter_null(db_session: AsyncSession) -> None:
    reporter = await create_user(db_session)
    report = await create_report(db_session, reporter=reporter)

    await db_session.execute(text("DELETE FROM users WHERE id = :id"), {"id": reporter.id})
    reporter_id = await db_session.scalar(
        text("SELECT reporter_id FROM reports WHERE id = :id"), {"id": report.id}
    )
    assert reporter_id is None


async def test_report_relationships_load(db_session: AsyncSession) -> None:
    reporter = await create_user(db_session)
    report = await create_report(db_session, reporter=reporter)
    db_session.add(ReportStatusHistory(report_id=report.id, to_status=ReportStatus.SUBMITTED))
    await db_session.flush()
    db_session.expunge_all()

    loaded = await db_session.scalar(
        select(Report)
        .where(Report.id == report.id)
        .options(
            selectinload(Report.category),
            selectinload(Report.reporter),
            selectinload(Report.status_history),
            selectinload(Report.media),
        )
    )
    assert loaded is not None
    assert loaded.reporter is not None and loaded.reporter.id == reporter.id
    assert loaded.category.id == report.category_id
    assert [h.to_status for h in loaded.status_history] == [ReportStatus.SUBMITTED]
    assert loaded.media == []


async def test_reference_sequence_increases(db_session: AsyncSession) -> None:
    first = await db_session.scalar(report_reference_seq.next_value())
    second = await db_session.scalar(report_reference_seq.next_value())
    assert isinstance(first, int)
    assert second > first


async def test_record_audit_adds_row_without_commit(db_session: AsyncSession) -> None:
    actor = await create_user(db_session)
    entry = await record_audit(
        db_session,
        action="report.created",
        entity_type="report",
        entity_id="123",
        actor_user_id=actor.id,
        details={"reference": "RW-2026-000001"},
    )
    assert entry in db_session.new
    await db_session.flush()
    stored = await db_session.scalar(select(AuditLog).where(AuditLog.id == entry.id))
    assert stored is not None
    assert stored.details == {"reference": "RW-2026-000001"}
    assert stored.created_at is not None
