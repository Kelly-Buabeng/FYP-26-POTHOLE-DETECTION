"""web contract: taxonomy scheme, stages, versions, report events

Revision ID: 0007
Revises: 0006
Create Date: 2026-12-20 20:20:00+00:00

Backend vs web audit F-05, F-06, F-07, F-18:

* ``report_categories.scheme`` (``legacy`` | ``web``), ``web_parent_id`` and
  ``legacy_id`` map the 7 mobile codes onto the web taxonomy RW01..RW22 (the RW rows
  themselves are upserted by ``python -m rh.seed``).
* ``reports.stage`` (web lifecycle stage, backfilled from ``status``), ``version``
  (optimistic concurrency), ``web_category_id``, ``subtype_label`` and
  ``request_fingerprint``.
* CHECK constraints keep ``reports.status`` and the status history on the 10 legacy
  values, so existing routes never return a new status.
* ``report_events``: web-visible history of stage changes and staff actions.

Existing rows keep every value they had; the new NOT NULL columns get defaults.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "0007"
down_revision: str | Sequence[str] | None = "0006"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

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
STAGES = (
    "reported",
    "under_verification",
    "verified",
    "routed",
    "acknowledged",
    "assessment_scheduled",
    "prioritized",
    "assigned",
    "repair_scheduled",
    "in_progress",
    "repair_completed",
    "resolution_verified",
    "closed",
    "rejected",
    "duplicate",
    "expired",
    "transferred",
    "awaiting_resources",
    "on_hold",
    "escalated",
    "reopened",
)
STAGE_FOR_LEGACY = {
    "submitted": "reported",
    "under_review": "under_verification",
    "resolved": "resolution_verified",
}


def _in(column: str, values: tuple[str, ...]) -> str:
    return f"{column} IN (" + ", ".join("'" + v + "'" for v in values) + ")"


# The enum type already exists (0002 + 0006); never create or drop it here.
report_status = postgresql.ENUM(name="report_status", create_type=False)


def upgrade() -> None:
    # --- categories
    op.add_column(
        "report_categories",
        sa.Column("scheme", sa.String(length=16), server_default="legacy", nullable=False),
    )
    op.add_column("report_categories", sa.Column("web_parent_id", sa.Uuid(), nullable=True))
    op.add_column("report_categories", sa.Column("legacy_id", sa.Uuid(), nullable=True))
    op.create_foreign_key(
        op.f("fk_report_categories_web_parent_id_report_categories"),
        "report_categories",
        "report_categories",
        ["web_parent_id"],
        ["id"],
        ondelete="SET NULL",
    )
    op.create_foreign_key(
        op.f("fk_report_categories_legacy_id_report_categories"),
        "report_categories",
        "report_categories",
        ["legacy_id"],
        ["id"],
        ondelete="SET NULL",
    )
    op.create_check_constraint(
        op.f("ck_report_categories_scheme_values"),
        "report_categories",
        "scheme IN ('legacy', 'web')",
    )

    # --- reports
    op.add_column(
        "reports",
        sa.Column("stage", report_status, server_default="reported", nullable=False),
    )
    backfill = " ".join(f"WHEN '{old}' THEN '{new}'" for old, new in STAGE_FOR_LEGACY.items())
    # Built only from the frozen constants above, never from input.
    backfill_sql = f"UPDATE reports SET stage = (CASE status::text {backfill} ELSE status::text END)::report_status"  # noqa: E501, S608
    op.execute(backfill_sql)
    op.add_column("reports", sa.Column("version", sa.Integer(), server_default="1", nullable=False))
    op.add_column("reports", sa.Column("web_category_id", sa.Uuid(), nullable=True))
    op.add_column("reports", sa.Column("subtype_label", sa.String(length=120), nullable=True))
    op.add_column("reports", sa.Column("request_fingerprint", sa.String(length=64), nullable=True))
    op.create_index(op.f("ix_reports_stage"), "reports", ["stage"], unique=False)
    op.create_index(op.f("ix_reports_web_category_id"), "reports", ["web_category_id"])
    op.create_foreign_key(
        op.f("fk_reports_web_category_id_report_categories"),
        "reports",
        "report_categories",
        ["web_category_id"],
        ["id"],
        ondelete="RESTRICT",
    )
    op.create_check_constraint(
        op.f("ck_reports_status_legacy_values"), "reports", _in("status", LEGACY)
    )
    op.create_check_constraint(op.f("ck_reports_stage_values"), "reports", _in("stage", STAGES))
    op.create_check_constraint(op.f("ck_reports_version_positive"), "reports", "version >= 1")
    op.create_check_constraint(
        op.f("ck_report_status_history_to_status_legacy_values"),
        "report_status_history",
        _in("to_status", LEGACY),
    )
    op.create_check_constraint(
        op.f("ck_report_status_history_from_status_legacy_values"),
        "report_status_history",
        "from_status IS NULL OR " + _in("from_status", LEGACY),
    )

    # --- report events
    op.create_table(
        "report_events",
        sa.Column("report_id", sa.Uuid(), nullable=False),
        sa.Column("action", sa.String(length=50), nullable=False),
        sa.Column("from_stage", report_status, nullable=True),
        sa.Column("to_stage", report_status, nullable=True),
        sa.Column("actor_id", sa.Uuid(), nullable=True),
        sa.Column("note", sa.Text(), nullable=True),
        sa.Column("public", sa.Boolean(), server_default="false", nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("details", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "from_stage IS NULL OR " + _in("from_stage", STAGES),
            name=op.f("ck_report_events_from_stage_values"),
        ),
        sa.CheckConstraint(
            "to_stage IS NULL OR " + _in("to_stage", STAGES),
            name=op.f("ck_report_events_to_stage_values"),
        ),
        sa.ForeignKeyConstraint(
            ["actor_id"],
            ["users.id"],
            name=op.f("fk_report_events_actor_id_users"),
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["report_id"],
            ["reports.id"],
            name=op.f("fk_report_events_report_id_reports"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_report_events")),
    )
    op.create_index(op.f("ix_report_events_actor_id"), "report_events", ["actor_id"])
    op.create_index(
        "ix_report_events_report_id_created_at", "report_events", ["report_id", "created_at"]
    )


def downgrade() -> None:
    op.drop_index("ix_report_events_report_id_created_at", table_name="report_events")
    op.drop_index(op.f("ix_report_events_actor_id"), table_name="report_events")
    op.drop_table("report_events")
    op.drop_constraint(
        op.f("ck_report_status_history_from_status_legacy_values"),
        "report_status_history",
        type_="check",
    )
    op.drop_constraint(
        op.f("ck_report_status_history_to_status_legacy_values"),
        "report_status_history",
        type_="check",
    )
    op.drop_constraint(op.f("ck_reports_version_positive"), "reports", type_="check")
    op.drop_constraint(op.f("ck_reports_stage_values"), "reports", type_="check")
    op.drop_constraint(op.f("ck_reports_status_legacy_values"), "reports", type_="check")
    op.drop_constraint(
        op.f("fk_reports_web_category_id_report_categories"), "reports", type_="foreignkey"
    )
    op.drop_index(op.f("ix_reports_web_category_id"), table_name="reports")
    op.drop_index(op.f("ix_reports_stage"), table_name="reports")
    for column in ("request_fingerprint", "subtype_label", "web_category_id", "version", "stage"):
        op.drop_column("reports", column)
    op.drop_constraint(
        op.f("ck_report_categories_scheme_values"), "report_categories", type_="check"
    )
    op.drop_constraint(
        op.f("fk_report_categories_legacy_id_report_categories"),
        "report_categories",
        type_="foreignkey",
    )
    op.drop_constraint(
        op.f("fk_report_categories_web_parent_id_report_categories"),
        "report_categories",
        type_="foreignkey",
    )
    # RW rows are seed data that only exists with these columns; remove them so a
    # downgraded database does not offer web categories to the mobile routes.
    op.execute("DELETE FROM report_categories WHERE scheme = 'web'")
    for column in ("legacy_id", "web_parent_id", "scheme"):
        op.drop_column("report_categories", column)
