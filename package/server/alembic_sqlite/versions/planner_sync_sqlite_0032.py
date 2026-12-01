"""Coordinate live planner catalog refreshes across workers."""

from alembic import op
import sqlalchemy as sa

revision = "planner_sync_sqlite_0032"
down_revision = "planner_catalog_sqlite_0031"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("planner_catalog_sources", sa.Column("refresh_until", sa.BigInteger(), nullable=True))
    op.add_column("planner_catalog_sources", sa.Column("refresh_token", sa.String(32), nullable=True))


def downgrade() -> None:
    with op.batch_alter_table("planner_catalog_sources") as batch:
        batch.drop_column("refresh_token")
        batch.drop_column("refresh_until")
