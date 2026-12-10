"""Agencies (GHA, DUR, MMDAs, ...), their teams, and staff memberships.

Integrity rule enforced by the database: a membership's team must belong to the
membership's agency (composite FK ``(team_id, agency_id) -> teams(id, agency_id)``).
Teams that still have members cannot be deleted (deactivate them instead);
deleting an agency removes its teams and memberships.
"""

from __future__ import annotations

import uuid
from enum import StrEnum

from sqlalchemy import (
    Boolean,
    ForeignKey,
    ForeignKeyConstraint,
    String,
    Text,
    UniqueConstraint,
    true,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from rh.core.db import Base, TimestampMixin, UUIDPrimaryKeyMixin, pg_enum
from rh.modules.users.models import User


class AgencyType(StrEnum):
    GHA = "GHA"  # Ghana Highway Authority
    DUR = "DUR"  # Department of Urban Roads
    DFR = "DFR"  # Department of Feeder Roads
    MMDA = "MMDA"  # Metropolitan/Municipal/District Assembly
    MTTD = "MTTD"  # Police Motor Traffic and Transport Department
    NADMO = "NADMO"  # National Disaster Management Organisation
    NRSA = "NRSA"  # National Road Safety Authority
    UNIVERSITY = "UNIVERSITY"
    OTHER = "OTHER"


class MembershipPosition(StrEnum):
    OFFICER = "officer"
    SUPERVISOR = "supervisor"
    MANAGER = "manager"


class Agency(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "agencies"

    name: Mapped[str] = mapped_column(String(200))
    code: Mapped[str] = mapped_column(String(32), unique=True)
    agency_type: Mapped[AgencyType] = mapped_column(pg_enum(AgencyType, "agency_type"))
    description: Mapped[str | None] = mapped_column(Text)
    contact_email: Mapped[str | None] = mapped_column(String(320))
    contact_phone: Mapped[str | None] = mapped_column(String(32))
    region: Mapped[str | None] = mapped_column(String(100))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=true())

    teams: Mapped[list[Team]] = relationship(
        back_populates="agency",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="Team.name",
    )
    memberships: Mapped[list[AgencyMembership]] = relationship(
        back_populates="agency", cascade="all, delete-orphan", passive_deletes=True
    )

    def __repr__(self) -> str:
        return f"<Agency {self.code}>"


class Team(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "teams"
    __table_args__ = (
        UniqueConstraint("agency_id", "name"),
        # Target of the composite FK from agency_memberships.
        UniqueConstraint("id", "agency_id"),
    )

    agency_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("agencies.id", ondelete="CASCADE"), index=True
    )
    name: Mapped[str] = mapped_column(String(200))
    description: Mapped[str | None] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=true())

    agency: Mapped[Agency] = relationship(back_populates="teams")
    memberships: Mapped[list[AgencyMembership]] = relationship(
        back_populates="team",
        primaryjoin="Team.id == AgencyMembership.team_id",
        foreign_keys="AgencyMembership.team_id",
    )

    def __repr__(self) -> str:
        return f"<Team {self.name}>"


class AgencyMembership(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Links a staff user to one agency (and optionally one of its teams)."""

    __tablename__ = "agency_memberships"
    __table_args__ = (
        UniqueConstraint("user_id", "agency_id"),
        # NO ACTION (default): a team with members cannot be deleted, but deleting the
        # agency cascades to both teams and memberships in the same statement.
        ForeignKeyConstraint(
            ["team_id", "agency_id"],
            ["teams.id", "teams.agency_id"],
            name="fk_agency_memberships_team_id_teams",
        ),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    agency_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("agencies.id", ondelete="CASCADE"), index=True
    )
    team_id: Mapped[uuid.UUID | None] = mapped_column(index=True)
    position: Mapped[MembershipPosition] = mapped_column(
        pg_enum(MembershipPosition, "membership_position"),
        default=MembershipPosition.OFFICER,
        server_default=MembershipPosition.OFFICER.value,
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=true())

    user: Mapped[User] = relationship()
    agency: Mapped[Agency] = relationship(back_populates="memberships")
    # Joined on team_id only; the composite FK guarantees the agency matches.
    team: Mapped[Team | None] = relationship(
        back_populates="memberships",
        primaryjoin="Team.id == AgencyMembership.team_id",
        foreign_keys=[team_id],
    )
