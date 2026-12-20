"""staff actions: duplicate link and action retry keys

Revision ID: 0008
Revises: 0007
Create Date: 2026-12-20 21:30:00+00:00

Backend vs web audit F-07 (staff actions on the web routes):

* ``reports.duplicate_of_id``: the report a duplicate was merged into. The original
  report keeps its own id, reference and history.
* ``reports.priority_label``: the web's priority wording (``Urgent``, ``Next
  available``, ``Planned``); ``priority`` keeps the nearest mobile value.
* ``report_events.request_key`` / ``request_fingerprint``: the web sends a retry key
  with every staff command. A retry with the same key and body returns the current
  report; the same key with another body is 409. Keys are unique per actor.

Additive only: nullable columns and one partial unique index.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0008"
down_revision: str | Sequence[str] | None = "0007"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("reports", sa.Column("duplicate_of_id", sa.Uuid(), nullable=True))
    op.create_foreign_key(
        op.f("fk_reports_duplicate_of_id_reports"),
        "reports",
        "reports",
        ["duplicate_of_id"],
        ["id"],
        ondelete="SET NULL",
    )
    op.create_index(op.f("ix_reports_duplicate_of_id"), "reports", ["duplicate_of_id"])
    op.create_check_constraint(
        op.f("ck_reports_not_duplicate_of_self"), "reports", "duplicate_of_id <> id"
    )
    op.add_column("reports", sa.Column("priority_label", sa.String(32), nullable=True))
    op.add_column("report_events", sa.Column("request_key", sa.String(64), nullable=True))
    op.add_column("report_events", sa.Column("request_fingerprint", sa.String(64), nullable=True))
    op.create_index(
        "uq_report_events_actor_request_key",
        "report_events",
        ["actor_id", "request_key"],
        unique=True,
        postgresql_where=sa.text("request_key IS NOT NULL"),
    )


def downgrade() -> None:
    op.drop_index("uq_report_events_actor_request_key", table_name="report_events")
    op.drop_column("report_events", "request_fingerprint")
    op.drop_column("report_events", "request_key")
    op.drop_column("reports", "priority_label")
    op.drop_constraint(op.f("ck_reports_not_duplicate_of_self"), "reports", type_="check")
    op.drop_index(op.f("ix_reports_duplicate_of_id"), table_name="reports")
    op.drop_constraint(op.f("fk_reports_duplicate_of_id_reports"), "reports", type_="foreignkey")
    op.drop_column("reports", "duplicate_of_id")
