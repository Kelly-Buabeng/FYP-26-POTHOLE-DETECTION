"""Incidents and their link to reports (backend vs web audit F-04).

The web separates a citizen *report* (what one person submitted) from an *incident*
(the one physical issue, which several reports can describe). Here an incident is a
thin record over its **primary report**: stage, severity, priority and assignment are
read from that report, so staff actions (``rh.modules.web.actions``) stay the single
place where they change. An incident is created when its first report is verified,
never automatically on submission (web lifecycle doc: "never always create a new
issue"). Other reports join it when the reporter confirms a suggested match or staff
merge a duplicate.

No ML: matching is a PostGIS distance check using the category's ``dedup_radius_m``.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal
from enum import StrEnum
from typing import TYPE_CHECKING

from geoalchemy2 import Geography, WKTElement
from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from rh.core.db import Base, TimestampMixin, UUIDPrimaryKeyMixin
from rh.modules.reports.models import point

if TYPE_CHECKING:
    from rh.modules.reports.models import Report, ReportCategory


class IncidentLinkType(StrEnum):
    #: The report the incident was created from.
    PRIMARY = "primary"
    #: The reporter picked this incident as a match when submitting.
    CONFIRMED = "confirmed"
    #: Staff merged the report as a duplicate of a report of this incident.
    MERGED = "merged"


class Incident(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "incidents"

    title: Mapped[str] = mapped_column(String(200))
    #: RW category (``scheme = 'web'``).
    web_category_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("report_categories.id", ondelete="RESTRICT"), index=True
    )
    primary_report_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("reports.id", ondelete="RESTRICT"), unique=True
    )
    location: Mapped[WKTElement] = mapped_column(
        Geography(geometry_type="POINT", srid=4326, spatial_index=True), nullable=False
    )
    latitude: Mapped[Decimal] = mapped_column(Numeric(9, 6))
    longitude: Mapped[Decimal] = mapped_column(Numeric(9, 6))
    road: Mapped[str | None] = mapped_column(String(200))
    area: Mapped[str | None] = mapped_column(String(100))

    web_category: Mapped[ReportCategory] = relationship(foreign_keys=[web_category_id])
    primary_report: Mapped[Report] = relationship(foreign_keys=[primary_report_id])
    links: Mapped[list[IncidentReport]] = relationship(
        back_populates="incident",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="IncidentReport.created_at",
    )

    def set_location(self, latitude: float | Decimal, longitude: float | Decimal) -> None:
        lat = Decimal(str(latitude)).quantize(Decimal("0.000001"))
        lng = Decimal(str(longitude)).quantize(Decimal("0.000001"))
        self.latitude = lat
        self.longitude = lng
        self.location = point(lat, lng)


class IncidentReport(UUIDPrimaryKeyMixin, Base):
    """A report belongs to at most one incident."""

    __tablename__ = "incident_reports"
    __table_args__ = (
        CheckConstraint("link_type IN ('primary', 'confirmed', 'merged')", name="link_type_values"),
    )

    incident_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("incidents.id", ondelete="CASCADE"), index=True
    )
    report_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("reports.id", ondelete="CASCADE"), unique=True
    )
    link_type: Mapped[str] = mapped_column(String(16))
    linked_by_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL")
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    incident: Mapped[Incident] = relationship(back_populates="links")
