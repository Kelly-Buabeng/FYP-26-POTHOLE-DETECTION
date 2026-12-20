"""report observation fields

Revision ID: 0005
Revises: 0004
Create Date: 2026-12-20 20:00:00+00:00

Optional observation and assessment columns on ``reports`` for the web report form
(backend vs web audit F-16, F-31). Every column is nullable with no default, so
existing rows are untouched and older clients keep working.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0005"
down_revision: str | Sequence[str] | None = "0004"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_COLUMNS = (
    ("road", 200),
    ("landmark", 200),
    ("reported_region", 100),
    ("reported_district", 100),
    ("recurrence", 32),
    ("traffic_impact", 32),
    ("obstruction", 200),
    ("location_source", 16),
    ("match_decision", 16),
    ("severity", 16),
    ("priority_reason", 500),
)

# Frozen copies of the allowed values (do not import application enums in migrations).
_CHECKS = {
    "severity_values": ("severity", ("minor", "low", "moderate", "high", "critical")),
    "location_source_values": (
        "location_source",
        ("gps", "manual", "derived", "device", "adjusted"),
    ),
    "match_decision_values": ("match_decision", ("different", "uncertain", "confirm", "none")),
    "recurrence_values": ("recurrence", ("Unknown", "First noticed", "Recurring")),
    "traffic_impact_values": (
        "traffic_impact",
        ("Unknown", "None seen", "Slower traffic", "Blocked route"),
    ),
}


def _condition(column: str, values: tuple[str, ...]) -> str:
    listed = ", ".join("'" + value + "'" for value in values)
    return f"{column} IS NULL OR {column} IN ({listed})"


def upgrade() -> None:
    for name, length in _COLUMNS:
        op.add_column("reports", sa.Column(name, sa.String(length=length), nullable=True))
    for name, (column, values) in _CHECKS.items():
        op.create_check_constraint(
            op.f(f"ck_reports_{name}"), "reports", _condition(column, values)
        )


def downgrade() -> None:
    for name in _CHECKS:
        op.drop_constraint(op.f(f"ck_reports_{name}"), "reports", type_="check")
    for name, _length in reversed(_COLUMNS):
        op.drop_column("reports", name)
