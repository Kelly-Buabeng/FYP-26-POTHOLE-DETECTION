"""enable postgis

Revision ID: 0001
Revises:
Create Date: 2026-12-10 00:00:00+00:00
"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0001"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis")


def downgrade() -> None:
    # Intentionally a no-op: dropping PostGIS would destroy spatial_ref_sys and any
    # geometry columns, and the extension may be shared with other schemas.
    pass
