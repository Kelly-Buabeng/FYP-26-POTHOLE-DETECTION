"""report stage values

Revision ID: 0006
Revises: 0005
Create Date: 2026-12-20 20:10:00+00:00

Adds the 14 web lifecycle stages to the ``report_status`` enum type (backend vs web
audit F-06). ``ALTER TYPE ... ADD VALUE`` runs in an autocommit block, outside the
migration transaction: a value added inside a transaction cannot be used until that
transaction commits, and migration 0007 uses these values as a column default. (The
transaction handling in ``env.py`` was fixed earlier; this keeps the enum change
independent of it.)

No existing row changes: ``reports.status`` keeps its legacy values, and a CHECK
constraint (0007) stops new values from ever being written there.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0006"
down_revision: str | Sequence[str] | None = "0005"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Frozen copies (do not import application enums in migrations).
LEGACY = (
    "submitted",
    "under_review",
    "verified",
    "assigned",
    "in_progress",
    "resolved",
    "closed",
    "rejected",
    "duplicate",
    "expired",
)
NEW_STAGES = (
    "reported",
    "under_verification",
    "routed",
    "acknowledged",
    "assessment_scheduled",
    "prioritized",
    "repair_scheduled",
    "repair_completed",
    "resolution_verified",
    "transferred",
    "awaiting_resources",
    "on_hold",
    "escalated",
    "reopened",
)


def upgrade() -> None:
    with op.get_context().autocommit_block():
        for value in NEW_STAGES:
            op.execute(sa.text(f"ALTER TYPE report_status ADD VALUE IF NOT EXISTS '{value}'"))


def downgrade() -> None:
    # PostgreSQL cannot drop enum values: rebuild the type with the legacy values only.
    # Safe because 0007's downgrade removed every column that could hold a new value.
    legacy = ", ".join("'" + value + "'" for value in LEGACY)
    op.execute("ALTER TYPE report_status RENAME TO report_status_with_stages")
    op.execute(f"CREATE TYPE report_status AS ENUM ({legacy})")
    op.execute("ALTER TABLE reports ALTER COLUMN status DROP DEFAULT")
    for table, column in (
        ("reports", "status"),
        ("report_status_history", "from_status"),
        ("report_status_history", "to_status"),
    ):
        op.execute(
            f"ALTER TABLE {table} ALTER COLUMN {column} TYPE report_status "
            f"USING {column}::text::report_status"
        )
    op.execute("ALTER TABLE reports ALTER COLUMN status SET DEFAULT 'submitted'")
    op.execute("DROP TYPE report_status_with_stages")
