"""Identity models: users, roles, permissions and their association tables.

These are the shared identity models that any module may import (modules
README, rule 4). Roles and their permissions are loaded eagerly (``selectin``)
with the user, so ``user.role_codes`` / ``user.permission_codes`` never trigger
lazy IO once a ``User`` has been loaded with ``select(User)``.

Note for async code: when you create a ``User`` yourself, assign ``roles``
before flushing (``User(..., roles=[...])``); an unloaded collection on an
already-persisted object cannot be lazy-loaded under asyncio.
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Table,
    Text,
    func,
    true,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from rh.core.db import Base, TimestampMixin, UUIDPrimaryKeyMixin

user_roles = Table(
    "user_roles",
    Base.metadata,
    Column("user_id", ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
    Column("role_id", ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True, index=True),
    Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False),
)

role_permissions = Table(
    "role_permissions",
    Base.metadata,
    Column("role_id", ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True),
    Column(
        "permission_id",
        ForeignKey("permissions.id", ondelete="CASCADE"),
        primary_key=True,
        index=True,
    ),
    Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False),
)


class Permission(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A fine-grained capability, e.g. ``reports:create`` (see ``rbac.PermissionCode``)."""

    __tablename__ = "permissions"

    code: Mapped[str] = mapped_column(String(64), unique=True)
    description: Mapped[str | None] = mapped_column(Text)

    def __repr__(self) -> str:
        return f"<Permission {self.code}>"


class Role(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A named bundle of permissions, e.g. ``citizen`` (see ``rbac.RoleCode``)."""

    __tablename__ = "roles"

    code: Mapped[str] = mapped_column(String(64), unique=True)
    name: Mapped[str] = mapped_column(String(100))
    description: Mapped[str | None] = mapped_column(Text)

    permissions: Mapped[list[Permission]] = relationship(
        secondary=role_permissions, lazy="selectin", order_by=Permission.code
    )

    def __repr__(self) -> str:
        return f"<Role {self.code}>"


class User(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A person using RoadWatch: citizen, agency staff or administrator.

    A user has an email, a phone number or both. ``password_hash`` is optional
    because citizens may sign in with phone OTP only. ``email`` is stored
    lowercase (enforced by a CHECK - normalise in the service) and ``phone`` in
    E.164 format (``+233241234567``).
    """

    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("email IS NOT NULL OR phone IS NOT NULL", name="email_or_phone"),
        CheckConstraint("email = lower(email)", name="email_lowercase"),
        CheckConstraint(r"phone ~ '^\+[1-9][0-9]{6,14}$'", name="phone_e164"),
    )

    email: Mapped[str | None] = mapped_column(String(320), unique=True)
    phone: Mapped[str | None] = mapped_column(String(16), unique=True)
    full_name: Mapped[str | None] = mapped_column(String(200))
    password_hash: Mapped[str | None] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=true())
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")
    phone_verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    email_verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    trust_score: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    # Embedded as the ``ver`` claim of access tokens; bumping it (password change,
    # deactivation) invalidates every access token issued before (RW-SEC-03).
    token_version: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    # Two-step login (TOTP), mandatory for every role except citizen. The secret is
    # AES-GCM encrypted (rh.core.keys); it exists but ``mfa_enabled_at`` is null while
    # enrolment is pending. ``totp_last_step`` blocks replay of an accepted code.
    totp_secret_encrypted: Mapped[str | None] = mapped_column(Text)
    mfa_enabled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    totp_last_step: Mapped[int | None] = mapped_column(BigInteger)

    roles: Mapped[list[Role]] = relationship(
        secondary=user_roles, lazy="selectin", order_by=Role.code
    )

    @property
    def role_codes(self) -> set[str]:
        """Codes of the user's roles, e.g. ``{"citizen"}``."""
        return {role.code for role in self.roles}

    @property
    def permission_codes(self) -> set[str]:
        """Union of the permission codes granted by all of the user's roles."""
        return {perm.code for role in self.roles for perm in role.permissions}

    @property
    def requires_mfa(self) -> bool:
        """Every role other than ``citizen`` must use two-step login (PLAN.md §9)."""
        return bool(self.role_codes - {"citizen"})

    @property
    def mfa_enabled(self) -> bool:
        return self.mfa_enabled_at is not None

    def has_role(self, *codes: str) -> bool:
        """True if the user has at least one of ``codes``."""
        return not self.role_codes.isdisjoint(codes)

    def has_permissions(self, *codes: str) -> bool:
        """True if the user has every one of ``codes``."""
        return set(codes) <= self.permission_codes

    def __repr__(self) -> str:
        return f"<User {self.id}>"
