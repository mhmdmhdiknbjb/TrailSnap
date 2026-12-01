"""Save the published venue address with each planner session."""

from alembic import op
import sqlalchemy as sa

revision = "planner_address_sqlite_0033"
down_revision = "planner_sync_sqlite_0032"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("planner_catalog_sessions", sa.Column("venue_address", sa.Text(), nullable=True))
    op.execute("""
        UPDATE planner_catalog_sessions
        SET venue_address = (
            SELECT p.address FROM planner_catalog_places p
            WHERE p.id = planner_catalog_sessions.place_id
        )
        WHERE place_id IS NOT NULL
    """)


def downgrade() -> None:
    with op.batch_alter_table("planner_catalog_sessions") as batch:
        batch.drop_column("venue_address")
