"""enquiries

Revision ID: 0012
Revises: 0011
Create Date: 2026-12-20 20:09:27.985881+00:00

Backend vs web audit F-34: ``enquiries`` from the public contact form (stored only; the
client IP is kept as an HMAC). New table only.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0012"
down_revision: str | Sequence[str] | None = "0011"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "enquiries",
        sa.Column("email", sa.String(length=320), nullable=False),
        sa.Column("topic", sa.String(length=32), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("ip_hash", sa.String(length=64), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.CheckConstraint(
            "topic IN ('General', 'Partnerships', 'Accessibility')",
            name=op.f("ck_enquiries_topic_values"),
        ),
        sa.CheckConstraint("email = lower(email)", name=op.f("ck_enquiries_email_lowercase")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_enquiries")),
    )
    op.create_index(op.f("ix_enquiries_created_at"), "enquiries", ["created_at"], unique=False)
    op.create_index(op.f("ix_enquiries_ip_hash"), "enquiries", ["ip_hash"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_enquiries_ip_hash"), table_name="enquiries")
    op.drop_index(op.f("ix_enquiries_created_at"), table_name="enquiries")
    op.drop_table("enquiries")
