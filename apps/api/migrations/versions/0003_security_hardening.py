"""security hardening

Revision ID: 0003
Revises: 0002
Create Date: 2026-12-10 12:00:00+00:00

Adds ``users.token_version``: embedded as the ``ver`` claim of access tokens and
bumped on password change / deactivation, so earlier access tokens stop working
immediately instead of living until they expire (docs/security/SECURITY_REVIEW.md,
RW-SEC-03). Existing rows get 0, which matches access tokens issued before this
migration (they have no ``ver`` claim and count as version 0).
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0003"
down_revision: str | Sequence[str] | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column("token_version", sa.Integer(), server_default="0", nullable=False),
    )


def downgrade() -> None:
    op.drop_column("users", "token_version")
