"""Idempotent seed of reference data.

Run against ``DATABASE_URL`` (after ``alembic upgrade head``)::

    make seed            # or: python -m rh.seed

It upserts (safe to run any number of times):

* roles, permissions and the role -> permission mapping (``rh.modules.users.rbac``);
  the mapping is authoritative: stale grants on the four system roles are removed;
* the hazard categories and subtypes of PLAN.md §4 (``CATEGORY_SEED``);
* a demo agency ``UG-ESTATES`` (University of Ghana Estates) with one team;
* an administrator account, only when ``SEED_ADMIN_EMAIL`` and ``SEED_ADMIN_PASSWORD``
  are set (an existing account gets the role but keeps its password).

Tests reuse :func:`seed_reference_data` / :func:`seed_rbac`; they only flush, the
caller commits.
"""

from __future__ import annotations

import asyncio
import logging
import uuid
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import delete, select, tuple_, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

import rh.models  # noqa: F401 - register every model
from rh.core.config import get_settings
from rh.core.db import dispose_engine, get_sessionmaker
from rh.core.logging import configure_logging
from rh.core.security import hash_password
from rh.modules.agencies.models import Agency, AgencyType, Team
from rh.modules.reports.models import CategoryScheme, ReportCategory, ReportPriority
from rh.modules.reports.taxonomy import RW_PARENT_FOR_LEGACY, WEB_TAXONOMY
from rh.modules.users.models import Permission, Role, User, role_permissions
from rh.modules.users.rbac import (
    DEFAULT_ROLE_PERMISSIONS,
    PERMISSION_DESCRIPTIONS,
    ROLE_DEFINITIONS,
    RoleCode,
)

logger = logging.getLogger("rh.seed")

P = ReportPriority


@dataclass(frozen=True)
class CategorySeed:
    code: str
    name: str
    description: str
    requires_photo: bool
    default_priority: ReportPriority
    expires_after_hours: int | None
    dedup_radius_m: int | None
    #: (code suffix, name, priority override or None)
    subtypes: list[tuple[str, str, ReportPriority | None]] = field(default_factory=list)


#: PLAN.md §4 hazard categories. Subtypes inherit photo/expiry/dedup settings.
CATEGORY_SEED: list[CategorySeed] = [
    CategorySeed(
        "pothole",
        "Pothole",
        "Holes and surface failures in the road.",
        requires_photo=True,
        default_priority=P.MEDIUM,
        expires_after_hours=None,
        dedup_radius_m=15,
        subtypes=[
            ("small", "Small pothole", P.LOW),
            ("large", "Large pothole", P.HIGH),
            ("cluster", "Cluster of potholes", P.HIGH),
            ("road_collapse", "Road collapse", P.CRITICAL),
        ],
    ),
    CategorySeed(
        "traffic_signal",
        "Traffic signal fault",
        "Traffic lights that are off, stuck or damaged (matched by junction).",
        requires_photo=False,
        default_priority=P.HIGH,
        expires_after_hours=None,
        dedup_radius_m=None,
        subtypes=[
            ("all_out", "All lights out", P.CRITICAL),
            ("stuck_red", "Stuck on red", None),
            ("flashing", "Flashing", P.MEDIUM),
            ("wrong_phase", "Wrong phase / timing", P.MEDIUM),
            ("damaged_pole", "Damaged pole", None),
        ],
    ),
    CategorySeed(
        "obstruction",
        "Obstruction",
        "Temporary obstruction of the road. Expires after 6 hours unless re-confirmed.",
        requires_photo=False,
        default_priority=P.MEDIUM,
        expires_after_hours=6,
        dedup_radius_m=50,
        subtypes=[
            ("broken_down_vehicle", "Broken-down vehicle", None),
            ("debris", "Debris", None),
            ("fallen_tree", "Fallen tree", P.HIGH),
            ("abandoned_vehicle", "Abandoned vehicle", P.LOW),
        ],
    ),
    CategorySeed(
        "accident",
        "Accident",
        "Road traffic accident. Expires after 3 hours.",
        requires_photo=False,
        default_priority=P.HIGH,
        expires_after_hours=3,
        dedup_radius_m=100,
        subtypes=[
            ("collision", "Collision", None),
            ("overturned_vehicle", "Overturned vehicle", P.CRITICAL),
        ],
    ),
    CategorySeed(
        "flooding",
        "Flooding",
        "Flooded or washed-out road. Expires after 24 hours.",
        requires_photo=False,
        default_priority=P.HIGH,
        expires_after_hours=24,
        dedup_radius_m=150,
        subtypes=[
            ("road_flooded", "Road flooded", None),
            ("washed_out_section", "Washed-out section", P.CRITICAL),
        ],
    ),
    CategorySeed(
        "infrastructure",
        "Road infrastructure",
        "Damaged or missing road furniture and drainage.",
        requires_photo=True,
        default_priority=P.MEDIUM,
        expires_after_hours=None,
        dedup_radius_m=25,
        subtypes=[
            ("missing_drain_cover", "Missing manhole / drain cover", P.HIGH),
            ("damaged_guardrail", "Damaged guardrail", None),
            ("missing_sign", "Missing road sign", None),
            ("broken_streetlight", "Broken streetlight", P.LOW),
            ("collapsed_culvert", "Collapsed culvert", P.HIGH),
        ],
    ),
    CategorySeed(
        "pedestrian",
        "Pedestrian hazard",
        "Hazards on walkways, footbridges and sidewalks.",
        requires_photo=True,
        default_priority=P.MEDIUM,
        expires_after_hours=None,
        dedup_radius_m=25,
        subtypes=[
            ("open_drain", "Open drain on walkway", P.HIGH),
            ("broken_footbridge", "Broken footbridge", P.HIGH),
            ("blocked_sidewalk", "Blocked sidewalk", P.LOW),
        ],
    ),
]

DEMO_AGENCY = {
    "code": "UG-ESTATES",
    "name": "University of Ghana Estates",
    "agency_type": AgencyType.UNIVERSITY,
    "description": "Estates directorate maintaining roads on the University of Ghana campus.",
    "region": "Greater Accra",
}
DEMO_TEAM = {"name": "Roads Maintenance", "description": "Campus road repairs."}


async def _upsert(
    session: AsyncSession,
    model: Any,
    rows: list[dict[str, Any]],
    *,
    key: str | list[str],
    update: list[str],
) -> dict[Any, uuid.UUID]:
    """``INSERT .. ON CONFLICT (key) DO UPDATE``; returns ``{key value: id}``."""
    if not rows:
        return {}
    keys = [key] if isinstance(key, str) else key
    stmt = insert(model).values([{"id": uuid.uuid4(), **row} for row in rows])
    stmt = stmt.on_conflict_do_update(
        index_elements=keys, set_={col: stmt.excluded[col] for col in update}
    )
    cols = [getattr(model, k) for k in keys]
    result = await session.execute(stmt.returning(model.id, *cols))
    return {(row[1] if len(keys) == 1 else tuple(row[1:])): row[0] for row in result}


async def seed_rbac(session: AsyncSession) -> dict[str, uuid.UUID]:
    """Upsert roles, permissions and the role -> permission mapping. Returns role ids."""
    perm_ids = await _upsert(
        session,
        Permission,
        [
            {"code": code.value, "description": desc}
            for code, desc in PERMISSION_DESCRIPTIONS.items()
        ],
        key="code",
        update=["description"],
    )
    role_ids = await _upsert(
        session,
        Role,
        [
            {"code": code.value, "name": name, "description": desc}
            for code, (name, desc) in ROLE_DEFINITIONS.items()
        ],
        key="code",
        update=["name", "description"],
    )

    wanted = {
        (role_ids[role.value], perm_ids[perm.value])
        for role, perms in DEFAULT_ROLE_PERMISSIONS.items()
        for perm in perms
    }
    await session.execute(
        insert(role_permissions)
        .values([{"role_id": r, "permission_id": p} for r, p in sorted(wanted)])
        .on_conflict_do_nothing()
    )
    # The mapping is authoritative for the system roles: drop stale grants.
    await session.execute(
        delete(role_permissions).where(
            role_permissions.c.role_id.in_(role_ids.values()),
            tuple_(role_permissions.c.role_id, role_permissions.c.permission_id).not_in(wanted),
        )
    )
    await session.flush()
    return role_ids


async def seed_categories(session: AsyncSession) -> dict[str, uuid.UUID]:
    """Upsert hazard categories and their subtypes. Returns ``{code: id}``."""
    update_cols = [
        "name",
        "description",
        "parent_id",
        "requires_photo",
        "default_priority",
        "expires_after_hours",
        "dedup_radius_m",
        "sort_order",
        "is_active",
    ]
    parents = [
        {
            "code": c.code,
            "name": c.name,
            "description": c.description,
            "parent_id": None,
            "requires_photo": c.requires_photo,
            "default_priority": c.default_priority,
            "expires_after_hours": c.expires_after_hours,
            "dedup_radius_m": c.dedup_radius_m,
            "sort_order": (i + 1) * 10,
            "is_active": True,
        }
        for i, c in enumerate(CATEGORY_SEED)
    ]
    ids = await _upsert(session, ReportCategory, parents, key="code", update=update_cols)

    children = [
        {
            "code": f"{c.code}.{suffix}",
            "name": name,
            "description": None,
            "parent_id": ids[c.code],
            "requires_photo": c.requires_photo,
            "default_priority": priority or c.default_priority,
            "expires_after_hours": c.expires_after_hours,
            "dedup_radius_m": c.dedup_radius_m,
            "sort_order": (j + 1) * 10,
            "is_active": True,
        }
        for c in CATEGORY_SEED
        for j, (suffix, name, priority) in enumerate(c.subtypes)
    ]
    ids |= await _upsert(session, ReportCategory, children, key="code", update=update_cols)
    ids |= await _seed_web_taxonomy(session, ids, update_cols)
    await session.flush()
    return ids


async def _seed_web_taxonomy(
    session: AsyncSession, legacy_ids: dict[str, uuid.UUID], update_cols: list[str]
) -> dict[str, uuid.UUID]:
    """Upsert RW01..RW22 (``scheme='web'``) and link them with the legacy codes (F-05)."""
    rows = [
        {
            "code": c.code,
            "name": c.title,
            "description": c.group,
            "parent_id": None,
            "requires_photo": False,
            "default_priority": next(
                s.default_priority for s in CATEGORY_SEED if s.code == c.legacy_code
            ),
            "expires_after_hours": c.expires_after_hours,
            "dedup_radius_m": c.dedup_radius_m,
            "sort_order": 1000 + (i + 1) * 10,
            "is_active": True,
            "scheme": CategoryScheme.WEB.value,
            "legacy_id": legacy_ids[c.legacy_code],
        }
        for i, c in enumerate(WEB_TAXONOMY)
    ]
    web_ids = await _upsert(
        session,
        ReportCategory,
        rows,
        key="code",
        update=[*update_cols, "scheme", "legacy_id"],
    )
    for legacy_code, rw_code in RW_PARENT_FOR_LEGACY.items():
        await session.execute(
            update(ReportCategory)
            .where(ReportCategory.id == legacy_ids[legacy_code])
            .values(web_parent_id=web_ids[rw_code])
        )
    return web_ids


async def seed_demo_agency(session: AsyncSession) -> uuid.UUID:
    """Upsert the ``UG-ESTATES`` demo agency and its team. Returns the agency id."""
    agency_ids = await _upsert(
        session,
        Agency,
        [{**DEMO_AGENCY, "is_active": True}],
        key="code",
        update=["name", "agency_type", "description", "region"],
    )
    agency_id = agency_ids[DEMO_AGENCY["code"]]
    await _upsert(
        session,
        Team,
        [{**DEMO_TEAM, "agency_id": agency_id}],
        key=["agency_id", "name"],
        update=["description"],
    )
    await session.flush()
    return agency_id


async def seed_reference_data(session: AsyncSession) -> None:
    """Seed roles/permissions, categories and the demo agency (flushes, no commit)."""
    await seed_rbac(session)
    await seed_categories(session)
    await seed_demo_agency(session)


async def seed_admin_user(session: AsyncSession, email: str, password: str) -> User:
    """Create the administrator account; a no-op when it already exists as an administrator.

    Refuses (``RuntimeError``) when the email belongs to an existing account that is
    *not* an administrator: anyone can self-register an email address before the seed
    runs, and granting that account the role would hand administration to whoever chose
    its password (RW-SEC-18). Promote existing accounts through ``PUT /users/{id}/roles``.
    """
    email = email.strip().lower()
    admin_role = await session.scalar(select(Role).where(Role.code == RoleCode.ADMINISTRATOR))
    if admin_role is None:
        raise RuntimeError("Run seed_rbac() before seed_admin_user().")
    user = await session.scalar(select(User).where(User.email == email))
    if user is not None and admin_role not in user.roles:
        raise RuntimeError(
            f"An account with email {email!r} already exists and is not an administrator; "
            "refusing to promote it (it may have been registered by someone else). Choose "
            "another SEED_ADMIN_EMAIL, or have an administrator grant the role via the API."
        )
    if user is None:
        now = datetime.now(UTC)
        user = User(
            email=email,
            full_name="Administrator",
            password_hash=hash_password(password),
            is_active=True,
            is_verified=True,
            email_verified_at=now,
            roles=[admin_role],
        )
        session.add(user)
    await session.flush()
    return user


async def main() -> None:
    settings = get_settings()
    configure_logging(settings.log_level)
    try:
        async with get_sessionmaker()() as session:
            await seed_reference_data(session)
            password = (
                settings.seed_admin_password.get_secret_value()
                if settings.seed_admin_password
                else ""
            )
            if settings.seed_admin_email and password:
                await seed_admin_user(session, settings.seed_admin_email, password)
                logger.info("administrator account ensured")
            else:
                logger.info("SEED_ADMIN_EMAIL/SEED_ADMIN_PASSWORD not set; no admin user seeded")
            await session.commit()
        logger.info("seed complete")
    finally:
        await dispose_engine()


if __name__ == "__main__":
    asyncio.run(main())
