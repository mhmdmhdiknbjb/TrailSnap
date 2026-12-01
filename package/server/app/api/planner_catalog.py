import time
from collections import defaultdict
from datetime import date
from math import degrees
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, Request
from pydantic import BaseModel, Field
from sqlalchemy import or_, select

from app.api.planner import Account, Database
from app.db.models.planner_catalog import (
    CatalogEvent, CatalogImportRun, CatalogPlace, CatalogPlaceRef, CatalogSession, CatalogSource,
)
from app.dependencies import BaseResponse
from app.schemas.planner_catalog import (
    EventCategory, EventResult, PlaceCategory, PlaceResult, SessionResult, SourceReference, SourceStatus,
)
from app.schemas.planner_profile import Activity
from app.service.catalog_events import day_bounds, published_address
from app.service.planner_catalog import EARTH_RADIUS_KM, SOURCES, distance_km, normalize, utc

router = APIRouter(prefix="/planner/catalog", tags=["Planner catalog"])


class PlaceFilters(BaseModel):
    category: PlaceCategory | None = None
    activity: Activity | None = None
    neighborhood: str | None = Field(default=None, max_length=100)
    north: float | None = Field(default=None, ge=-90, le=90)
    south: float | None = Field(default=None, ge=-90, le=90)
    east: float | None = Field(default=None, ge=-180, le=180)
    west: float | None = Field(default=None, ge=-180, le=180)
    lat: float | None = Field(default=None, ge=-90, le=90)
    lon: float | None = Field(default=None, ge=-180, le=180)
    radius_km: float | None = Field(default=None, gt=0, le=100)
    limit: int = Field(default=30, ge=1, le=100)
    offset: int = Field(default=0, ge=0)


class ShowtimeFilters(BaseModel):
    day: date | None = None
    category: EventCategory | None = None
    activity: Activity | None = None
    max_price_toman: int | None = Field(default=None, ge=0, le=9_007_199_254_740_991)
    limit: int = Field(default=30, ge=1, le=100)
    offset: int = Field(default=0, ge=0)


def reference(row):
    return SourceReference(
        source=row.source_key, external_id=row.external_id, url=row.url, received_at=utc(row.received_at),
        attribution=SOURCES[row.source_key][1],
    )


def event_result(event):
    return EventResult(
        id=event.id, title=event.title, category=event.category, activity=event.activity,
        description=event.description, reference=reference(event),
    )


def single_address(addresses):
    return next(iter(addresses)) if len(addresses) == 1 else None


@router.get("/places", response_model=BaseResponse[list[PlaceResult]])
def places(db: Database, user: Account, query: Annotated[PlaceFilters, Query()]):
    stmt = select(CatalogPlace).join(CatalogSource).where(CatalogSource.enabled.is_(True), CatalogPlace.active.is_(True))
    for column, value in [(CatalogPlace.category, query.category), (CatalogPlace.activity, query.activity),
                          (CatalogPlace.normalized_neighborhood, normalize(query.neighborhood) if query.neighborhood else None)]:
        if value is not None:
            stmt = stmt.where(column == value)
    bounds = (query.south, query.north, query.west, query.east)
    if any(value is not None for value in bounds):
        if None in bounds or query.south > query.north or query.west > query.east:
            raise HTTPException(422, "Supply valid south, north, west and east bounds")
        stmt = stmt.where(CatalogPlace.latitude.between(query.south, query.north),
                          CatalogPlace.longitude.between(query.west, query.east))

    center = (query.lat, query.lon, query.radius_km)
    if any(value is not None for value in center):
        if None in center:
            raise HTTPException(422, "lat, lon and radius_km must be supplied together")
        # Prefilter latitude only, avoiding incorrect longitude edges at the poles or date line.
        lat_delta = degrees(query.radius_km / EARTH_RADIUS_KM)
        neighbors = []
        stmt = stmt.where(CatalogPlace.latitude.between(query.lat - lat_delta, query.lat + lat_delta))
        for place in db.scalars(stmt):
            distance = distance_km(query.lat, query.lon, place.latitude, place.longitude)
            if distance <= query.radius_km:
                neighbors.append((distance, place))
        neighbors.sort(key=lambda result: (result[0], result[1].id))
        rows = [(place, round(distance, 3)) for distance, place in neighbors[query.offset:query.offset + query.limit]]
    else:
        stmt = stmt.order_by(CatalogPlace.normalized_name, CatalogPlace.id).offset(query.offset).limit(query.limit)
        rows = [(place, None) for place in db.scalars(stmt)]

    refs = {}
    addresses = defaultdict(set)
    if rows:
        for ref in db.scalars(select(CatalogPlaceRef).join(CatalogSource).where(
            CatalogPlaceRef.place_id.in_([place.id for place, _ in rows]), CatalogSource.enabled.is_(True),
        ).order_by(CatalogPlaceRef.source_key, CatalogPlaceRef.external_id)):
            refs.setdefault(ref.place_id, []).append(reference(ref))
            if address := published_address(ref.source_fields.get("address")):
                addresses[ref.place_id].add(address)
    return BaseResponse.success([PlaceResult(
        id=place.id, name=place.name, alternate_names=place.alternate_names, category=place.category, activity=place.activity,
        address=place.address or single_address(addresses[place.id]), neighborhood=place.neighborhood,
        latitude=place.latitude, longitude=place.longitude,
        opening_hours=place.opening_hours, moods=place.moods, distance_km=distance, references=refs.get(place.id, []),
    ) for place, distance in rows])


def session_filters(query):
    filters = [
        CatalogSession.starts_at >= int(time.time()),
        or_(CatalogSession.sale_status.is_(None), CatalogSession.sale_status != "cancelled"),
        CatalogSource.enabled.is_(True),
    ]
    if query.day is not None:
        start, end = day_bounds(query.day)
        filters += [CatalogSession.starts_at >= start, CatalogSession.starts_at < end]
    if query.category is not None:
        filters.append(CatalogEvent.category == query.category)
    if query.activity is not None:
        filters.append(CatalogEvent.activity == query.activity)
    if query.max_price_toman is not None:
        filters.append(CatalogSession.price_max_toman <= query.max_price_toman)
    return filters


def refresh_for_search(request, db, day):
    live = getattr(request.app.state, "catalog_live", None)
    if live and (day is None or day_bounds(day)[1] > time.time()):
        live.request(db)


@router.get("/sessions", response_model=BaseResponse[list[SessionResult]])
def sessions(request: Request, db: Database, user: Account, query: Annotated[ShowtimeFilters, Query()]):
    refresh_for_search(request, db, query.day)
    stmt = (
        select(CatalogSession, CatalogEvent).join(CatalogEvent)
        .join(CatalogSource, CatalogSource.key == CatalogSession.source_key)
        .where(*session_filters(query)).order_by(CatalogSession.starts_at, CatalogSession.id)
        .offset(query.offset).limit(query.limit)
    )
    rows = db.execute(stmt).all()
    place_ids = {row.place_id for row, _ in rows if row.place_id is not None}
    accessible_places = dict(db.execute(
        select(CatalogPlace.id, CatalogPlace.address).join(CatalogSource).where(
            CatalogPlace.id.in_(place_ids), CatalogPlace.active.is_(True), CatalogSource.enabled.is_(True),
        )
    ).tuples().all()) if place_ids else {}
    provider_addresses = defaultdict(set)
    if accessible_places and any(not row.venue_address for row, _ in rows):
        source_keys = {row.source_key for row, _ in rows if not row.venue_address}
        for ref in db.scalars(select(CatalogPlaceRef).where(
            CatalogPlaceRef.place_id.in_(accessible_places), CatalogPlaceRef.source_key.in_(source_keys),
        )):
            if address := published_address(ref.source_fields.get("address")):
                provider_addresses[ref.source_key, ref.place_id].add(address)
    return BaseResponse.success([SessionResult(
        id=row.id, event=event_result(event), place_id=row.place_id if row.place_id in accessible_places else None,
        venue_name=row.venue_name, venue_address=(
            row.venue_address or single_address(provider_addresses[row.source_key, row.place_id])
            or accessible_places.get(row.place_id)
        ),
        starts_at=utc(row.starts_at), ends_at=utc(row.ends_at),
        price_min_toman=row.price_min_toman, price_max_toman=row.price_max_toman,
        sale_status=row.sale_status, ticket_url=row.ticket_url, reference=reference(row),
    ) for row, event in rows])


@router.get("/events", response_model=BaseResponse[list[EventResult]])
def events(request: Request, db: Database, user: Account, query: Annotated[ShowtimeFilters, Query()]):
    refresh_for_search(request, db, query.day)
    stmt = (
        select(CatalogEvent).join(CatalogSession).join(CatalogSource, CatalogSource.key == CatalogSession.source_key)
        .where(*session_filters(query)).group_by(CatalogEvent.id)
        .order_by(CatalogEvent.id).offset(query.offset).limit(query.limit)
    )
    return BaseResponse.success([event_result(event) for event in db.scalars(stmt)])


def source_states(db, live):
    rows = {row.key: row for row in db.scalars(select(CatalogSource))}
    result = []
    now = int(time.time())
    for key, (url, attribution) in SOURCES.items():
        row = rows.get(key)
        run = db.scalar(select(CatalogImportRun).where(CatalogImportRun.source_key == key).order_by(CatalogImportRun.id.desc()).limit(1))
        result.append(SourceStatus(
            source=key, url=url, attribution=attribution, enabled=row.enabled if row else False,
            last_success_at=utc(row.last_success_at) if row else None,
            last_run_at=utc(run.finished_at) if run else None, last_outcome=run.outcome if run else None,
            counts=run.counts if run else None,
            refreshing=live.in_progress(key, row, now) if live else False,
        ))
    return BaseResponse.success(result)


@router.get("/sources", response_model=BaseResponse[list[SourceStatus]])
def sources(request: Request, db: Database, user: Account):
    return source_states(db, getattr(request.app.state, "catalog_live", None))


@router.post("/refresh", response_model=BaseResponse[list[SourceStatus]], status_code=202)
def request_refresh(request: Request, db: Database, user: Account):
    live = getattr(request.app.state, "catalog_live", None)
    if live is None:
        raise HTTPException(503, "Catalog sync is unavailable")
    live.request(db, max_age=60)
    return source_states(db, live)
