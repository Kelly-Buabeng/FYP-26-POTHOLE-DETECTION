"""User accounts: lookup, self-service, administration and role assignment.

Services commit their own unit of work (modules README, rule 2) and write audit rows
in the same transaction. ``AgencyMembership`` / ``Agency`` / ``Team`` are read here
under the shared-identity exception of the modules README (rule 4): memberships are
part of a user's identity (which agency a staff member works for).
"""

from __future__ import annotations

import uuid
from collections.abc import Sequence
from datetime import UTC, datetime

from fastapi import Request
from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from rh.core.errors import ConflictError, NotFoundError, ValidationAppError
from rh.core.security import hash_password, verify_password
from rh.modules.agencies.models import Agency, AgencyMembership, Team
from rh.modules.audit.service import record_audit
from rh.modules.auth.breached import ensure_not_breached
from rh.modules.auth.sms import mask_phone
from rh.modules.auth.tokens import invalidate_access_tokens, revoke_all_refresh_tokens
from rh.modules.users.models import Role, User
from rh.modules.users.rbac import RoleCode
from rh.modules.users.schemas import (
    MembershipOut,
    PasswordChange,
    RoleOut,
    UserAdminUpdate,
    UserCreate,
    UserOut,
    UserSelfUpdate,
)

# ----------------------------------------------------------------------------- lookups


def _user_query():
    return select(User).options(selectinload(User.roles).selectinload(Role.permissions))


async def get_user(session: AsyncSession, user_id: uuid.UUID) -> User:
    """The user with ``user_id`` (roles + permissions loaded); 404 ``NOT_FOUND``."""
    user = await session.scalar(_user_query().where(User.id == user_id))
    if user is None:
        raise NotFoundError("User not found.")
    return user


async def get_user_by_email(session: AsyncSession, email: str) -> User | None:
    return await session.scalar(_user_query().where(User.email == email))


async def get_user_by_phone(session: AsyncSession, phone: str) -> User | None:
    return await session.scalar(_user_query().where(User.phone == phone))


async def get_roles_by_codes(session: AsyncSession, codes: Sequence[str]) -> list[Role]:
    """Roles for ``codes`` (all must exist - they are seeded by ``rh.seed``)."""
    wanted = sorted({str(code) for code in codes})
    roles = list(
        (
            await session.scalars(
                select(Role).where(Role.code.in_(wanted)).options(selectinload(Role.permissions))
            )
        ).all()
    )
    missing = set(wanted) - {role.code for role in roles}
    if missing:
        raise RuntimeError(f"Roles {sorted(missing)} are missing; run `python -m rh.seed`.")
    return sorted(roles, key=lambda role: role.code)


# ----------------------------------------------------------------------------- output


async def _memberships_by_user(
    session: AsyncSession, user_ids: Sequence[uuid.UUID]
) -> dict[uuid.UUID, list[AgencyMembership]]:
    result: dict[uuid.UUID, list[AgencyMembership]] = {uid: [] for uid in user_ids}
    if not user_ids:
        return result
    rows = await session.scalars(
        select(AgencyMembership)
        .where(AgencyMembership.user_id.in_(user_ids))
        .options(selectinload(AgencyMembership.agency), selectinload(AgencyMembership.team))
        .order_by(AgencyMembership.created_at)
    )
    for membership in rows:
        result[membership.user_id].append(membership)
    return result


def _user_out(user: User, memberships: Sequence[AgencyMembership]) -> UserOut:
    return UserOut(
        id=user.id,
        email=user.email,
        phone=user.phone,
        full_name=user.full_name,
        is_active=user.is_active,
        is_verified=user.is_verified,
        roles=sorted(user.role_codes),
        permissions=sorted(user.permission_codes),
        memberships=[
            MembershipOut(
                agency_id=m.agency_id,
                agency_name=m.agency.name,
                agency_code=m.agency.code,
                team_id=m.team_id,
                team_name=m.team.name if m.team else None,
                position=m.position,
                is_active=m.is_active,
            )
            for m in memberships
        ],
        mfa_required=user.requires_mfa,
        mfa_enabled=user.mfa_enabled,
        created_at=user.created_at,
        last_login_at=user.last_login_at,
    )


async def to_user_out(session: AsyncSession, user: User) -> UserOut:
    """Build the public :class:`UserOut` (roles, permissions, memberships)."""
    memberships = await _memberships_by_user(session, [user.id])
    return _user_out(user, memberships[user.id])


async def to_user_outs(session: AsyncSession, users: Sequence[User]) -> list[UserOut]:
    memberships = await _memberships_by_user(session, [u.id for u in users])
    return [_user_out(u, memberships[u.id]) for u in users]


# ----------------------------------------------------------------------------- creation


async def _check_unique(session: AsyncSession, email: str | None, phone: str | None) -> None:
    if email and await session.scalar(select(User.id).where(User.email == email)):
        raise ConflictError("An account with this email already exists.", code="EMAIL_TAKEN")
    if phone and await session.scalar(select(User.id).where(User.phone == phone)):
        raise ConflictError("An account with this phone number already exists.", code="PHONE_TAKEN")


async def _insert_user(session: AsyncSession, user: User) -> User:
    """Flush a new user, translating a unique-constraint race into ``*_TAKEN``."""
    try:
        async with session.begin_nested():
            session.add(user)
            await session.flush()
    except IntegrityError as exc:
        text = str(exc.orig)
        if "uq_users_phone" in text:
            raise ConflictError(
                "An account with this phone number already exists.", code="PHONE_TAKEN"
            ) from exc
        if "uq_users_email" in text:
            raise ConflictError(
                "An account with this email already exists.", code="EMAIL_TAKEN"
            ) from exc
        raise
    return user


async def create_citizen(
    session: AsyncSession,
    *,
    email: str | None = None,
    phone: str | None = None,
    full_name: str | None = None,
    password: str | None = None,
    phone_verified: bool = False,
) -> User:
    """Create (flush, no commit) a self-registered user with exactly the ``citizen`` role.

    Raises 409 ``EMAIL_TAKEN`` / ``PHONE_TAKEN``.
    """
    await _check_unique(session, email, phone)
    now = datetime.now(UTC)
    user = User(
        email=email,
        phone=phone,
        full_name=full_name,
        password_hash=hash_password(password) if password else None,
        is_active=True,
        is_verified=phone_verified,
        phone_verified_at=now if phone_verified else None,
        roles=await get_roles_by_codes(session, [RoleCode.CITIZEN]),
    )
    return await _insert_user(session, user)


async def release_unverified_phone(
    session: AsyncSession, user: User, request: Request | None = None
) -> None:
    """Remove a phone number that ``user`` claimed but never verified (flush, no commit).

    Called when another person proves ownership of the number by SMS (RW-SEC-16). The
    account keeps its email, so the ``email_or_phone`` constraint still holds.
    """
    phone = user.phone
    if phone is None or user.phone_verified_at is not None or user.email is None:
        raise ValueError("Only an unverified phone on an account with an email can be released.")
    user.phone = None
    await session.flush()
    await record_audit(
        session,
        action="user.phone_released",
        entity_type="user",
        entity_id=user.id,
        details={"phone": mask_phone(phone), "reason": "verified_by_its_owner"},
        request=request,
    )


async def create_user(
    session: AsyncSession, actor: User, data: UserCreate, request: Request | None = None
) -> User:
    """Administrator creates a (staff) account with roles and an optional membership.

    The account (and its phone number, if given) is marked verified because an
    administrator vouches for it.
    Raises 409 ``EMAIL_TAKEN`` / ``PHONE_TAKEN`` and 422 ``VALIDATION_ERROR`` for an
    unknown agency or a team outside that agency, 422 ``PASSWORD_BREACHED``.
    """
    await ensure_not_breached(data.password, field="body.password")
    await _check_unique(session, data.email, data.phone)
    if data.membership is not None:
        await _validate_membership(session, data.membership.agency_id, data.membership.team_id)

    user = User(
        email=data.email,
        phone=data.phone,
        full_name=data.full_name,
        password_hash=hash_password(data.password),
        is_active=True,
        is_verified=True,
        phone_verified_at=datetime.now(UTC) if data.phone else None,
        roles=await get_roles_by_codes(session, data.roles),
    )
    await _insert_user(session, user)
    if data.membership is not None:
        session.add(
            AgencyMembership(
                user_id=user.id,
                agency_id=data.membership.agency_id,
                team_id=data.membership.team_id,
                position=data.membership.position,
            )
        )
        await session.flush()

    await record_audit(
        session,
        action="user.created",
        entity_type="user",
        entity_id=user.id,
        actor_user_id=actor.id,
        details={
            "roles": sorted(user.role_codes),
            "agency_id": str(data.membership.agency_id) if data.membership else None,
        },
        request=request,
    )
    await session.commit()
    return user


async def _validate_membership(
    session: AsyncSession, agency_id: uuid.UUID, team_id: uuid.UUID | None
) -> None:
    if await session.scalar(select(Agency.id).where(Agency.id == agency_id)) is None:
        raise ValidationAppError(
            "Agency not found.",
            details=[{"field": "body.membership.agency_id", "message": "Unknown agency."}],
        )
    if team_id is not None:
        team_agency = await session.scalar(select(Team.agency_id).where(Team.id == team_id))
        if team_agency != agency_id:
            raise ValidationAppError(
                "Team not found in this agency.",
                details=[
                    {
                        "field": "body.membership.team_id",
                        "message": "Team does not belong to the agency.",
                    }
                ],
            )


# ----------------------------------------------------------------------------- self-service


async def update_me(session: AsyncSession, user: User, data: UserSelfUpdate) -> User:
    user.full_name = data.full_name
    await session.commit()
    return user


async def change_password(
    session: AsyncSession, user: User, data: PasswordChange, request: Request | None = None
) -> None:
    """Change the password (current one required); revoke every refresh token and
    invalidate every access token (the caller must sign in again).

    422 ``INVALID_CURRENT_PASSWORD`` when the current password is wrong or the account
    has none (OTP-only), 422 ``PASSWORD_UNCHANGED`` when the new one equals it, 422
    ``PASSWORD_BREACHED`` when the new one is common or known breached.
    """
    if not user.password_hash or not verify_password(data.current_password, user.password_hash):
        raise ValidationAppError(
            "The current password is incorrect.",
            code="INVALID_CURRENT_PASSWORD",
            details=[{"field": "body.current_password", "message": "Incorrect password."}],
        )
    if data.new_password == data.current_password:
        raise ValidationAppError(
            "The new password must be different from the current one.",
            code="PASSWORD_UNCHANGED",
            details=[{"field": "body.new_password", "message": "Same as the current password."}],
        )
    await ensure_not_breached(data.new_password, field="body.new_password")
    user.password_hash = hash_password(data.new_password)
    invalidate_access_tokens(user)  # including the one used for this request
    revoked = await revoke_all_refresh_tokens(session, user.id)
    await record_audit(
        session,
        action="user.password_changed",
        entity_type="user",
        entity_id=user.id,
        actor_user_id=user.id,
        details={"revoked_refresh_tokens": revoked},
        request=request,
    )
    await session.commit()


# ----------------------------------------------------------------------------- administration


def _escape_like(value: str) -> str:
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


async def list_users(
    session: AsyncSession,
    *,
    offset: int,
    limit: int,
    role: str | None = None,
    is_active: bool | None = None,
    search: str | None = None,
) -> tuple[list[User], int]:
    """Users newest first, filtered by role code, active flag and a name/email/phone search."""
    filters = []
    if role:
        filters.append(User.roles.any(Role.code == role))
    if is_active is not None:
        filters.append(User.is_active.is_(is_active))
    if search:
        pattern = f"%{_escape_like(search)}%"
        filters.append(
            or_(
                User.full_name.ilike(pattern, escape="\\"),
                User.email.ilike(pattern, escape="\\"),
                User.phone.ilike(pattern, escape="\\"),
            )
        )

    total = await session.scalar(select(func.count()).select_from(User).where(*filters)) or 0
    users = (
        await session.scalars(
            _user_query()
            .where(*filters)
            .order_by(User.created_at.desc(), User.id)
            .offset(offset)
            .limit(limit)
        )
    ).all()
    return list(users), total


async def admin_update_user(
    session: AsyncSession,
    actor: User,
    user_id: uuid.UUID,
    data: UserAdminUpdate,
    request: Request | None = None,
) -> User:
    """Update ``full_name`` / ``is_active``. Deactivating revokes all refresh tokens.

    409 ``CANNOT_DEACTIVATE_SELF`` when an administrator tries to disable themselves.
    """
    user = await get_user(session, user_id)
    fields = data.model_dump(exclude_unset=True)
    if fields.get("full_name") is not None:
        user.full_name = fields["full_name"]
    new_active = fields.get("is_active")
    if new_active is not None and new_active != user.is_active:
        if user.id == actor.id and not new_active:
            raise ConflictError(
                "You cannot deactivate your own account.", code="CANNOT_DEACTIVATE_SELF"
            )
        user.is_active = new_active
        revoked = 0
        if not new_active:
            invalidate_access_tokens(user)  # stay invalid if the account is re-enabled
            revoked = await revoke_all_refresh_tokens(session, user.id)
        await record_audit(
            session,
            action="user.status_changed",
            entity_type="user",
            entity_id=user.id,
            actor_user_id=actor.id,
            details={"is_active": new_active, "revoked_refresh_tokens": revoked},
            request=request,
        )
    await session.commit()
    return user


async def replace_roles(
    session: AsyncSession,
    actor: User,
    user_id: uuid.UUID,
    codes: Sequence[str],
    request: Request | None = None,
) -> User:
    """Replace the user's role set. Effective immediately (roles are read per request).

    409 ``CANNOT_REMOVE_OWN_ADMIN_ROLE`` when an administrator would drop their own
    administrator role (prevents locking the platform out of administration).
    """
    user = await get_user(session, user_id)
    new_codes = {str(code) for code in codes}
    if (
        user.id == actor.id
        and RoleCode.ADMINISTRATOR in user.role_codes
        and RoleCode.ADMINISTRATOR not in new_codes
    ):
        raise ConflictError(
            "You cannot remove your own administrator role.", code="CANNOT_REMOVE_OWN_ADMIN_ROLE"
        )
    before = sorted(user.role_codes)
    user.roles = await get_roles_by_codes(session, sorted(new_codes))
    after = sorted(user.role_codes)
    if before != after:
        await record_audit(
            session,
            action="user.roles_changed",
            entity_type="user",
            entity_id=user.id,
            actor_user_id=actor.id,
            details={"before": before, "after": after},
            request=request,
        )
    await session.commit()
    return user


async def list_roles(session: AsyncSession) -> list[RoleOut]:
    roles = (
        await session.scalars(
            select(Role).options(selectinload(Role.permissions)).order_by(Role.code)
        )
    ).all()
    return [
        RoleOut(
            id=role.id,
            code=role.code,
            name=role.name,
            description=role.description,
            permissions=[perm.code for perm in role.permissions],
        )
        for role in roles
    ]
