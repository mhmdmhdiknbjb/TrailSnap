"""Create the Tehran planner catalog and import provenance."""

from alembic import op
import sqlalchemy as sa

revision = "planner_catalog_sqlite_0031"
down_revision = "planner_sqlite_0030"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table('planner_catalog_sources',
    sa.Column('key', sa.String(length=24), nullable=False),
    sa.Column('enabled', sa.Boolean(), nullable=False),
    sa.Column('last_success_at', sa.BigInteger(), nullable=True),
    sa.PrimaryKeyConstraint('key')
    )
    op.create_table('planner_catalog_events',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('source_key', sa.String(length=24), nullable=False),
    sa.Column('external_id', sa.String(length=250), nullable=False),
    sa.Column('url', sa.Text(), nullable=False),
    sa.Column('received_at', sa.BigInteger(), nullable=False),
    sa.Column('title', sa.Text(), nullable=False),
    sa.Column('category', sa.String(length=24), nullable=False),
    sa.Column('activity', sa.String(length=24), nullable=False),
    sa.Column('description', sa.Text(), nullable=True),
    sa.ForeignKeyConstraint(['source_key'], ['planner_catalog_sources.key'], ),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('source_key', 'external_id', name='uq_catalog_event_source')
    )
    op.create_index(op.f('ix_planner_catalog_events_activity'), 'planner_catalog_events', ['activity'], unique=False)
    op.create_index(op.f('ix_planner_catalog_events_category'), 'planner_catalog_events', ['category'], unique=False)
    op.create_table('planner_catalog_places',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('source_key', sa.String(length=24), nullable=False),
    sa.Column('name', sa.Text(), nullable=False),
    sa.Column('normalized_name', sa.Text(), nullable=False),
    sa.Column('alternate_names', sa.JSON(), nullable=False),
    sa.Column('category', sa.String(length=24), nullable=False),
    sa.Column('activity', sa.String(length=24), nullable=False),
    sa.Column('address', sa.Text(), nullable=True),
    sa.Column('neighborhood', sa.Text(), nullable=True),
    sa.Column('normalized_neighborhood', sa.Text(), nullable=True),
    sa.Column('latitude', sa.Float(), nullable=True),
    sa.Column('longitude', sa.Float(), nullable=True),
    sa.Column('opening_hours', sa.Text(), nullable=True),
    sa.Column('moods', sa.JSON(), nullable=False),
    sa.Column('active', sa.Boolean(), nullable=False),
    sa.CheckConstraint('(latitude IS NULL) = (longitude IS NULL)', name='ck_catalog_place_coords'),
    sa.ForeignKeyConstraint(['source_key'], ['planner_catalog_sources.key'], ),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_planner_catalog_places_activity'), 'planner_catalog_places', ['activity'], unique=False)
    op.create_index(op.f('ix_planner_catalog_places_category'), 'planner_catalog_places', ['category'], unique=False)
    op.create_index(op.f('ix_planner_catalog_places_latitude'), 'planner_catalog_places', ['latitude'], unique=False)
    op.create_index(op.f('ix_planner_catalog_places_longitude'), 'planner_catalog_places', ['longitude'], unique=False)
    op.create_index(op.f('ix_planner_catalog_places_normalized_name'), 'planner_catalog_places', ['normalized_name'], unique=False)
    op.create_index(op.f('ix_planner_catalog_places_normalized_neighborhood'), 'planner_catalog_places', ['normalized_neighborhood'], unique=False)
    op.create_table('planner_catalog_runs',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('source_key', sa.String(length=24), nullable=False),
    sa.Column('started_at', sa.BigInteger(), nullable=False),
    sa.Column('finished_at', sa.BigInteger(), nullable=False),
    sa.Column('outcome', sa.String(length=12), nullable=False),
    sa.Column('counts', sa.JSON(), nullable=False),
    sa.Column('notes', sa.JSON(), nullable=False),
    sa.ForeignKeyConstraint(['source_key'], ['planner_catalog_sources.key'], ),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_planner_catalog_runs_source_key'), 'planner_catalog_runs', ['source_key'], unique=False)
    op.create_table('planner_catalog_place_refs',
    sa.Column('source_key', sa.String(length=24), nullable=False),
    sa.Column('external_id', sa.String(length=250), nullable=False),
    sa.Column('place_id', sa.Integer(), nullable=False),
    sa.Column('url', sa.Text(), nullable=True),
    sa.Column('received_at', sa.BigInteger(), nullable=False),
    sa.Column('source_fields', sa.JSON(), nullable=False),
    sa.ForeignKeyConstraint(['place_id'], ['planner_catalog_places.id'], ),
    sa.ForeignKeyConstraint(['source_key'], ['planner_catalog_sources.key'], ),
    sa.PrimaryKeyConstraint('source_key', 'external_id')
    )
    op.create_index(op.f('ix_planner_catalog_place_refs_place_id'), 'planner_catalog_place_refs', ['place_id'], unique=False)
    op.create_table('planner_catalog_sessions',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('source_key', sa.String(length=24), nullable=False),
    sa.Column('external_id', sa.String(length=250), nullable=False),
    sa.Column('url', sa.Text(), nullable=True),
    sa.Column('event_id', sa.Integer(), nullable=False),
    sa.Column('place_id', sa.Integer(), nullable=True),
    sa.Column('venue_name', sa.Text(), nullable=True),
    sa.Column('starts_at', sa.BigInteger(), nullable=False),
    sa.Column('ends_at', sa.BigInteger(), nullable=True),
    sa.Column('price_min_toman', sa.BigInteger(), nullable=True),
    sa.Column('price_max_toman', sa.BigInteger(), nullable=True),
    sa.Column('sale_status', sa.String(length=20), nullable=True),
    sa.Column('ticket_url', sa.Text(), nullable=True),
    sa.Column('received_at', sa.BigInteger(), nullable=False),
    sa.CheckConstraint('(price_min_toman IS NULL OR price_min_toman >= 0) AND (price_max_toman IS NULL OR price_max_toman >= 0) AND (price_min_toman IS NULL OR price_max_toman IS NULL OR price_min_toman <= price_max_toman)', name='ck_catalog_session_price'),
    sa.CheckConstraint('ends_at IS NULL OR ends_at >= starts_at', name='ck_catalog_session_time'),
    sa.ForeignKeyConstraint(['event_id'], ['planner_catalog_events.id'], ),
    sa.ForeignKeyConstraint(['place_id'], ['planner_catalog_places.id'], ),
    sa.ForeignKeyConstraint(['source_key'], ['planner_catalog_sources.key'], ),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('source_key', 'external_id', name='uq_catalog_session_source')
    )
    op.create_index(op.f('ix_planner_catalog_sessions_event_id'), 'planner_catalog_sessions', ['event_id'], unique=False)
    op.create_index(op.f('ix_planner_catalog_sessions_place_id'), 'planner_catalog_sessions', ['place_id'], unique=False)
    op.create_index(op.f('ix_planner_catalog_sessions_starts_at'), 'planner_catalog_sessions', ['starts_at'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_planner_catalog_sessions_starts_at'), table_name='planner_catalog_sessions')
    op.drop_index(op.f('ix_planner_catalog_sessions_place_id'), table_name='planner_catalog_sessions')
    op.drop_index(op.f('ix_planner_catalog_sessions_event_id'), table_name='planner_catalog_sessions')
    op.drop_table('planner_catalog_sessions')
    op.drop_index(op.f('ix_planner_catalog_place_refs_place_id'), table_name='planner_catalog_place_refs')
    op.drop_table('planner_catalog_place_refs')
    op.drop_index(op.f('ix_planner_catalog_runs_source_key'), table_name='planner_catalog_runs')
    op.drop_table('planner_catalog_runs')
    op.drop_index(op.f('ix_planner_catalog_places_normalized_neighborhood'), table_name='planner_catalog_places')
    op.drop_index(op.f('ix_planner_catalog_places_normalized_name'), table_name='planner_catalog_places')
    op.drop_index(op.f('ix_planner_catalog_places_longitude'), table_name='planner_catalog_places')
    op.drop_index(op.f('ix_planner_catalog_places_latitude'), table_name='planner_catalog_places')
    op.drop_index(op.f('ix_planner_catalog_places_category'), table_name='planner_catalog_places')
    op.drop_index(op.f('ix_planner_catalog_places_activity'), table_name='planner_catalog_places')
    op.drop_table('planner_catalog_places')
    op.drop_index(op.f('ix_planner_catalog_events_category'), table_name='planner_catalog_events')
    op.drop_index(op.f('ix_planner_catalog_events_activity'), table_name='planner_catalog_events')
    op.drop_table('planner_catalog_events')
    op.drop_table('planner_catalog_sources')
