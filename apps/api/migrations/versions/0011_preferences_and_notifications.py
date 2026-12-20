"""preferences and notifications

Revision ID: 0011
Revises: 0010
Create Date: 2026-12-20 20:06:16.030807+00:00

Backend vs web audit F-27 (without data export and account deletion) and F-28:
``user_preferences`` (server-side settings only; device settings stay on the device),
``incident_follows``, ``saved_areas`` and ``notifications``. New tables only.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "0011"
down_revision: str | Sequence[str] | None = "0010"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "notifications",
        sa.Column("recipient_id", sa.Uuid(), nullable=False),
        sa.Column("topic", sa.String(length=32), nullable=False),
        sa.Column("message_key", sa.String(length=64), nullable=False),
        sa.Column("text", sa.String(length=500), nullable=False),
        sa.Column("entity_type", sa.String(length=16), nullable=True),
        sa.Column("entity_id", sa.Uuid(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("read_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.CheckConstraint(
            "topic IN ('Report status', 'Evidence request', 'Maintenance', "
            "'Followed incident', 'Saved area', 'Announcement')",
            name=op.f("ck_notifications_topic_values"),
        ),
        sa.ForeignKeyConstraint(
            ["recipient_id"],
            ["users.id"],
            name=op.f("fk_notifications_recipient_id_users"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_notifications")),
    )
    op.create_index(
        "ix_notifications_recipient_created",
        "notifications",
        ["recipient_id", "created_at"],
        unique=False,
    )
    op.create_table(
        "saved_areas",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], name=op.f("fk_saved_areas_user_id_users"), ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_saved_areas")),
    )
    op.create_index(op.f("ix_saved_areas_user_id"), "saved_areas", ["user_id"], unique=False)
    op.create_index(
        "uq_saved_areas_user_name",
        "saved_areas",
        ["user_id", sa.literal_column("lower(name)")],
        unique=True,
    )
    op.create_table(
        "user_preferences",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("use_location", sa.Boolean(), server_default="true", nullable=False),
        sa.Column("private_profile", sa.Boolean(), server_default="true", nullable=False),
        sa.Column("topics", postgresql.ARRAY(sa.String(length=32)), nullable=False),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("fk_user_preferences_user_id_users"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("user_id", name=op.f("pk_user_preferences")),
    )
    op.create_table(
        "incident_follows",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("incident_id", sa.Uuid(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.ForeignKeyConstraint(
            ["incident_id"],
            ["incidents.id"],
            name=op.f("fk_incident_follows_incident_id_incidents"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("fk_incident_follows_user_id_users"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_incident_follows")),
        sa.UniqueConstraint(
            "user_id", "incident_id", name=op.f("uq_incident_follows_user_id_incident_id")
        ),
    )
    op.create_index(
        op.f("ix_incident_follows_incident_id"), "incident_follows", ["incident_id"], unique=False
    )
    op.create_index(
        op.f("ix_incident_follows_user_id"), "incident_follows", ["user_id"], unique=False
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_incident_follows_user_id"), table_name="incident_follows")
    op.drop_index(op.f("ix_incident_follows_incident_id"), table_name="incident_follows")
    op.drop_table("incident_follows")
    op.drop_table("user_preferences")
    op.drop_index("uq_saved_areas_user_name", table_name="saved_areas")
    op.drop_index(op.f("ix_saved_areas_user_id"), table_name="saved_areas")
    op.drop_table("saved_areas")
    op.drop_index("ix_notifications_recipient_created", table_name="notifications")
    op.drop_table("notifications")
