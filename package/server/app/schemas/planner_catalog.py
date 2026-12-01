from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, model_validator

from app.schemas.planner_profile import Activity, Mood

PlaceCategory = Literal[
    "park", "attraction", "museum", "gallery", "cinema", "theatre",
    "cafe", "restaurant", "recreation", "sports", "event_venue",
]
EventCategory = Literal["film", "theatre", "workshop", "exhibition", "music", "city_event", "sports", "games"]
SaleStatus = Literal["on_sale", "sold_out", "closed", "cancelled", "announced"]
SourceKey = Literal["geofabrik", "irtourism", "davvvat", "tiwall", "cinematicket"]
SourceID = Annotated[str, Field(min_length=1, max_length=250)]
Money = Annotated[int, Field(ge=0, le=9_007_199_254_740_991, strict=True)]


class PlaceInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    external_id: SourceID
    url: HttpUrl | None = None
    name: str = Field(min_length=1)
    alternate_names: list[str] = Field(default_factory=list)
    category: PlaceCategory
    address: str | None = None
    address_reference: HttpUrl | None = None
    neighborhood: str | None = None
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    opening_hours: str | None = None
    moods: list[Mood] = Field(default_factory=list)
    active: bool = True

    @model_validator(mode="after")
    def coordinate_pair(self):
        if (self.latitude is None) != (self.longitude is None):
            raise ValueError("Both coordinates must be present")
        return self


class EventInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    external_id: SourceID
    url: HttpUrl
    title: str = Field(min_length=1)
    category: EventCategory
    description: str | None = None


class SessionInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    external_id: SourceID
    url: HttpUrl | None = None
    event_external_id: SourceID
    place_external_id: SourceID | None = None
    venue_name: str | None = None
    venue_address: str | None = None
    starts_at: int
    ends_at: int | None = None
    price_min_toman: Money | None = None
    price_max_toman: Money | None = None
    sale_status: SaleStatus | None = None
    ticket_url: HttpUrl | None = None

    @model_validator(mode="after")
    def ordered_values(self):
        for start, end in [(self.starts_at, self.ends_at), (self.price_min_toman, self.price_max_toman)]:
            if start is not None and end is not None and end < start:
                raise ValueError("End or upper bound precedes the lower bound")
        return self


class SourceReference(BaseModel):
    source: SourceKey
    external_id: str
    url: str | None
    received_at: datetime
    attribution: str | None


class PlaceResult(BaseModel):
    id: int
    name: str
    alternate_names: list[str]
    category: PlaceCategory
    activity: Activity
    address: str | None
    neighborhood: str | None
    latitude: float | None
    longitude: float | None
    opening_hours: str | None
    moods: list[Mood]
    distance_km: float | None
    references: list[SourceReference]


class EventResult(BaseModel):
    id: int
    title: str
    category: EventCategory
    activity: Activity
    description: str | None
    reference: SourceReference


class SessionResult(BaseModel):
    id: int
    event: EventResult
    place_id: int | None
    venue_name: str | None
    venue_address: str | None
    starts_at: datetime
    ends_at: datetime | None
    price_min_toman: int | None
    price_max_toman: int | None
    sale_status: SaleStatus | None
    ticket_url: str | None
    reference: SourceReference


class SourceStatus(BaseModel):
    source: SourceKey
    url: str
    attribution: str | None
    enabled: bool
    last_success_at: datetime | None
    last_run_at: datetime | None
    last_outcome: str | None
    counts: dict[str, dict[str, int]] | None
    refreshing: bool = False
