"""Seed data: idempotency, contents and the resulting RBAC mapping."""

from __future__ import annotations

from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from rh.core.security import verify_password
from rh.modules.agencies.models import Agency, AgencyType, Team
from rh.modules.reports.models import ReportCategory, ReportPriority
from rh.modules.reports.taxonomy import WEB_TAXONOMY
from rh.modules.users.models import Permission, Role, User, role_permissions
from rh.modules.users.rbac import PermissionCode, RoleCode
from rh.seed import CATEGORY_SEED, seed_admin_user, seed_reference_data
from tests.factories import create_user


async def _counts(session: AsyncSession) -> dict[str, int]:
    async def count(stmt: Select[tuple[int]]) -> int:
        return int(await session.scalar(stmt) or 0)

    return {
        "roles": await count(select(func.count()).select_from(Role)),
        "permissions": await count(select(func.count()).select_from(Permission)),
        "role_permissions": await count(select(func.count()).select_from(role_permissions)),
        "categories": await count(select(func.count()).select_from(ReportCategory)),
        "agencies": await count(select(func.count()).select_from(Agency)),
        "teams": await count(select(func.count()).select_from(Team)),
    }


async def test_seed_is_idempotent(db_session: AsyncSession) -> None:
    await seed_reference_data(db_session)
    first = await _counts(db_session)
    await seed_reference_data(db_session)
    second = await _counts(db_session)

    assert first == second
    expected_categories = (
        len(CATEGORY_SEED) + sum(len(c.subtypes) for c in CATEGORY_SEED) + len(WEB_TAXONOMY)
    )
    assert first["roles"] == 4
    assert first["permissions"] == len(PermissionCode)
    assert first["categories"] == expected_categories
    assert first["agencies"] == 1
    assert first["teams"] == 1


async def test_seeded_categories(db_session: AsyncSession) -> None:
    await seed_reference_data(db_session)
    rows = {c.code: c for c in (await db_session.execute(select(ReportCategory))).scalars().all()}
    pothole = rows["pothole"]
    assert pothole.parent_id is None
    assert pothole.requires_photo is True
    assert pothole.dedup_radius_m == 15
    assert pothole.expires_after_hours is None
    assert rows["pothole.large"].parent_id == pothole.id
    assert rows["pothole.road_collapse"].default_priority is ReportPriority.CRITICAL

    assert rows["obstruction"].expires_after_hours == 6
    assert rows["obstruction"].dedup_radius_m == 50
    assert rows["accident"].expires_after_hours == 3
    assert rows["flooding"].expires_after_hours == 24
    assert rows["flooding"].dedup_radius_m == 150
    assert rows["traffic_signal"].dedup_radius_m is None
    assert rows["obstruction.fallen_tree"].expires_after_hours == 6


async def test_seeded_demo_agency(db_session: AsyncSession) -> None:
    await seed_reference_data(db_session)
    agency = await db_session.scalar(select(Agency).where(Agency.code == "UG-ESTATES"))
    assert agency is not None
    assert agency.agency_type is AgencyType.UNIVERSITY
    assert agency.region == "Greater Accra"
    await db_session.refresh(agency, ["teams"])
    assert len(agency.teams) == 1


async def test_permission_codes_after_seeding(db_session: AsyncSession) -> None:
    await seed_reference_data(db_session)
    citizen = await create_user(db_session, roles=[RoleCode.CITIZEN])
    officer = await create_user(db_session, roles=[RoleCode.AUTHORITY_OFFICER])
    supervisor = await create_user(db_session, roles=[RoleCode.SUPERVISOR])
    admin = await create_user(db_session, roles=[RoleCode.ADMINISTRATOR])

    assert citizen.role_codes == {"citizen"}
    assert citizen.permission_codes == {"reports:create", "reports:read_own"}
    assert officer.permission_codes == {
        "reports:create",
        "reports:read_own",
        "reports:read_agency",
        "reports:update_status",
    }
    assert supervisor.permission_codes == officer.permission_codes | {"reports:assign"}
    assert admin.permission_codes == {code.value for code in PermissionCode}
    assert admin.has_permissions("audit:read", "users:manage")
    assert not citizen.has_role("administrator")


async def test_seed_removes_stale_grants(db_session: AsyncSession) -> None:
    await seed_reference_data(db_session)
    citizen = await db_session.scalar(select(Role).where(Role.code == "citizen"))
    audit = await db_session.scalar(select(Permission).where(Permission.code == "audit:read"))
    assert citizen is not None and audit is not None
    await db_session.execute(
        role_permissions.insert().values(role_id=citizen.id, permission_id=audit.id)
    )
    await seed_reference_data(db_session)
    granted = await db_session.scalar(
        select(func.count())
        .select_from(role_permissions)
        .where(
            role_permissions.c.role_id == citizen.id,
            role_permissions.c.permission_id == audit.id,
        )
    )
    assert granted == 0


async def test_seed_admin_user_is_idempotent(db_session: AsyncSession) -> None:
    await seed_reference_data(db_session)
    first = await seed_admin_user(db_session, "Admin@Example.com", "correct horse battery")
    second = await seed_admin_user(db_session, "admin@example.com", "another password")
    assert first.id == second.id
    users = await db_session.scalar(
        select(func.count()).select_from(User).where(User.email == "admin@example.com")
    )
    assert users == 1
    assert first.role_codes == {"administrator"}
    assert first.password_hash is not None
    assert verify_password("correct horse battery", first.password_hash)
