from sqlalchemy import (
    BigInteger, Boolean, CheckConstraint, Column, Float, ForeignKey,
    Integer, JSON, String, Text, UniqueConstraint,
)

from app.db.base import Base


class CatalogSource(Base):
    __tablename__ = "planner_catalog_sources"

    key = Column(String(24), primary_key=True)
    enabled = Column(Boolean, nullable=False, default=True)
    last_success_at = Column(BigInteger)
    refresh_until = Column(BigInteger)
    refresh_token = Column(String(32))


class CatalogImportRun(Base):
    __tablename__ = "planner_catalog_runs"

    id = Column(Integer, primary_key=True)
    source_key = Column(ForeignKey("planner_catalog_sources.key"), nullable=False, index=True)
    started_at = Column(BigInteger, nullable=False)
    finished_at = Column(BigInteger, nullable=False)
    outcome = Column(String(12), nullable=False)
    counts = Column(JSON, nullable=False)
    notes = Column(JSON, nullable=False)


class CatalogPlace(Base):
    __tablename__ = "planner_catalog_places"
    __table_args__ = (
        CheckConstraint("(latitude IS NULL) = (longitude IS NULL)", name="ck_catalog_place_coords"),
    )

    id = Column(Integer, primary_key=True)
    source_key = Column(ForeignKey("planner_catalog_sources.key"), nullable=False)
    name = Column(Text, nullable=False)
    normalized_name = Column(Text, nullable=False, index=True)
    alternate_names = Column(JSON, nullable=False, default=list)
    category = Column(String(24), nullable=False, index=True)
    activity = Column(String(24), nullable=False, index=True)
    address = Column(Text)
    neighborhood = Column(Text)
    normalized_neighborhood = Column(Text, index=True)
    latitude = Column(Float, index=True)
    longitude = Column(Float, index=True)
    opening_hours = Column(Text)
    moods = Column(JSON, nullable=False, default=list)
    active = Column(Boolean, nullable=False, default=True)


class CatalogPlaceRef(Base):
    __tablename__ = "planner_catalog_place_refs"

    source_key = Column(ForeignKey("planner_catalog_sources.key"), primary_key=True)
    external_id = Column(String(250), primary_key=True)
    place_id = Column(ForeignKey("planner_catalog_places.id"), nullable=False, index=True)
    url = Column(Text)
    received_at = Column(BigInteger, nullable=False)
    source_fields = Column(JSON, nullable=False)


class CatalogEvent(Base):
    __tablename__ = "planner_catalog_events"
    __table_args__ = (UniqueConstraint("source_key", "external_id", name="uq_catalog_event_source"),)

    id = Column(Integer, primary_key=True)
    source_key = Column(ForeignKey("planner_catalog_sources.key"), nullable=False)
    external_id = Column(String(250), nullable=False)
    url = Column(Text, nullable=False)
    received_at = Column(BigInteger, nullable=False)
    title = Column(Text, nullable=False)
    category = Column(String(24), nullable=False, index=True)
    activity = Column(String(24), nullable=False, index=True)
    description = Column(Text)


class CatalogSession(Base):
    __tablename__ = "planner_catalog_sessions"
    __table_args__ = (
        UniqueConstraint("source_key", "external_id", name="uq_catalog_session_source"),
        CheckConstraint("ends_at IS NULL OR ends_at >= starts_at", name="ck_catalog_session_time"),
        CheckConstraint(
            "(price_min_toman IS NULL OR price_min_toman >= 0) AND "
            "(price_max_toman IS NULL OR price_max_toman >= 0) AND "
            "(price_min_toman IS NULL OR price_max_toman IS NULL OR price_min_toman <= price_max_toman)",
            name="ck_catalog_session_price",
        ),
    )

    id = Column(Integer, primary_key=True)
    source_key = Column(ForeignKey("planner_catalog_sources.key"), nullable=False)
    external_id = Column(String(250), nullable=False)
    url = Column(Text)
    event_id = Column(ForeignKey("planner_catalog_events.id"), nullable=False, index=True)
    place_id = Column(ForeignKey("planner_catalog_places.id"), index=True)
    venue_name = Column(Text)
    venue_address = Column(Text)
    starts_at = Column(BigInteger, nullable=False, index=True)
    ends_at = Column(BigInteger)
    price_min_toman = Column(BigInteger)
    price_max_toman = Column(BigInteger)
    sale_status = Column(String(20))
    ticket_url = Column(Text)
    received_at = Column(BigInteger, nullable=False)
