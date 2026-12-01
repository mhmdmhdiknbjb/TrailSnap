import re
import time
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime, timezone
from math import asin, cos, radians, sin, sqrt

from sqlalchemy import select, update
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert

from app.db.models.planner_catalog import (
    CatalogEvent, CatalogImportRun, CatalogPlace, CatalogPlaceRef, CatalogSession, CatalogSource,
)
from app.db.session import SessionLocal

SOURCES = {
    "geofabrik": ("https://download.geofabrik.de/asia/iran/", "© OpenStreetMap contributors · ODbL"),
    "irtourism": ("https://huggingface.co/datasets/parsi-ai-nlpclass/IRTourism", "IRTourism · Apache-2.0"),
    "davvvat": ("https://davvvat.ir/explore?category=events", None),
    "tiwall": ("https://www.tiwall.com/", None),
    "cinematicket": ("https://cinematicket.org/", None),
}
PLACE_ACTIVITIES = {
    "park": "outdoors", "attraction": "arts", "museum": "arts", "gallery": "arts", "cinema": "cinema",
    "theatre": "arts", "cafe": "cafe", "restaurant": "restaurant", "recreation": "games", "sports": "sports",
    "event_venue": "live_events",
}
EVENT_ACTIVITIES = {
    "film": "cinema", "theatre": "arts", "workshop": "arts", "exhibition": "arts",
    "music": "live_events", "city_event": "live_events", "sports": "sports", "games": "games",
}
TRANSLATION = str.maketrans("يىك۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩\u200c\u200d", "ییک01234567890123456789  ")
EARTH_RADIUS_KM = 6371.0088


def normalize(value: str) -> str:
    value = unicodedata.normalize("NFKC", value).translate(TRANSLATION)
    return " ".join(re.sub(r"[^\w\s]|_", " ", value.casefold()).split())


def utc(epoch: int | None):
    return datetime.fromtimestamp(epoch, timezone.utc) if epoch is not None else None


def distance_km(lat1, lon1, lat2, lon2):
    lat1, lat2 = radians(lat1), radians(lat2)
    fraction = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin(radians(lon2 - lon1) / 2) ** 2
    return 2 * EARTH_RADIUS_KM * asin(min(1, sqrt(fraction)))


def ensure_source(db, key):
    insert = sqlite_insert if db.bind.dialect.name == "sqlite" else pg_insert
    db.execute(insert(CatalogSource).values(key=key, enabled=True).on_conflict_do_nothing(index_elements=["key"]))


def run_import(key, loader, *, now=None):
    started = int(time.time()) if now is None else now
    counts = {name: Counter() for name in ("places", "events", "sessions")}
    notes = []
    with SessionLocal.begin() as db:
        ensure_source(db, key)
    try:
        places, events, sessions = loader(counts, notes)
        if not (places or events or sessions) and any(c["rejected"] for c in counts.values()):
            raise ValueError("Every input record was rejected")
        with SessionLocal.begin() as db:
            # Serialize imports for the same source, including across worker processes.
            db.execute(update(CatalogSource).where(CatalogSource.key == key).values(enabled=CatalogSource.enabled))
            received = int(time.time()) if now is None else now
            import_rows(db, key, received, places, events, sessions, counts, notes)
            outcome = "partial" if any(c["rejected"] for c in counts.values()) else "success"
            if outcome == "success":
                db.get(CatalogSource, key).last_success_at = received
            db.add(CatalogImportRun(source_key=key, started_at=started, finished_at=received, outcome=outcome, counts=counts, notes=notes))
    except Exception as error:
        with SessionLocal.begin() as db:
            db.add(CatalogImportRun(
                source_key=key, started_at=started, finished_at=int(time.time()), outcome="failed",
                counts={name: {"rejected": values["rejected"]} for name, values in counts.items()},
                notes=[*notes, type(error).__name__],
            ))
        raise
    return {"source": key, "outcome": outcome, "counts": counts, "notes": notes}


def apply_fields(record, fields):
    changed = False
    for key, value in fields.items():
        if getattr(record, key) != value:
            setattr(record, key, value)
            changed = True
    return changed


def place_names(place):
    return {normalize(name) for name in [place.name, *place.alternate_names]} - {""}


def same_place(incoming, candidate):
    if incoming.address and candidate.address and normalize(incoming.address) == normalize(candidate.address):
        return True
    return (
        incoming.latitude is not None and candidate.latitude is not None
        and distance_km(incoming.latitude, incoming.longitude, candidate.latitude, candidate.longitude) <= .12
    )


def import_rows(db, key, now, places, events, sessions, counts, notes):
    place_refs = {
        ref.external_id: (ref, place)
        for ref, place in db.execute(select(CatalogPlaceRef, CatalogPlace).join(CatalogPlace).where(CatalogPlaceRef.source_key == key))
    }
    known_names = defaultdict(dict)
    if places and key != "geofabrik":
        for candidate in db.scalars(select(CatalogPlace).where(CatalogPlace.active.is_(True))):
            for name in place_names(candidate):
                known_names[name][candidate.id] = candidate
    for item in places:
        values_from_source = item.model_dump(mode="json", exclude={"external_id", "url", "address_reference"})
        raw = {**values_from_source}
        if item.address_reference:
            raw["address_reference"] = str(item.address_reference)
        values = {
            **values_from_source, "normalized_name": normalize(item.name), "activity": PLACE_ACTIVITIES[item.category],
            "normalized_neighborhood": normalize(item.neighborhood) if item.neighborhood else None,
        }
        url = str(item.url) if item.url else None
        if item.external_id in place_refs:
            ref, place = place_refs[item.external_id]
            old_names = place_names(place) if known_names and place.source_key == key else set()
            changed = apply_fields(ref, {"url": url, "source_fields": raw})
            if place.source_key == key:
                changed = apply_fields(place, values) or changed
            for name in old_names - place_names(place):
                known_names[name].pop(place.id, None)
            counts["places"]["updated" if changed else "unchanged"] += 1
            ref.received_at = now
        else:
            same_names = {id_: p for name in place_names(item) for id_, p in known_names.get(name, {}).items()}
            matches = [p for p in same_names.values() if same_place(item, p)]
            if len(matches) == 1:
                place = matches[0]
                counts["places"]["matched"] += 1
            else:
                if same_names:
                    counts["places"]["ambiguous"] += 1
                    if len(notes) < 30:
                        notes.append(f"Unresolved place {item.external_id}: {item.name}")
                place = CatalogPlace(source_key=key, **values)
                db.add(place)
                db.flush([place])
                counts["places"]["added"] += 1
            ref = CatalogPlaceRef(source_key=key, external_id=item.external_id, place_id=place.id, url=url, received_at=now, source_fields=raw)
            db.add(ref)
            place_refs[item.external_id] = (ref, place)
        if key != "geofabrik":
            for name in place_names(place):
                known_names[name][place.id] = place

    def store(model, records, name, transform):
        stored = {r.external_id: r for r in db.scalars(select(model).where(model.source_key == key))}
        for item in records:
            values = transform(item)
            if values is None:
                counts[name]["rejected"] += 1
                if len(notes) < 30:
                    notes.append(f"Unresolved {name} reference {item.external_id}")
                continue
            prior = stored.get(item.external_id)
            if prior is None:
                prior = model(source_key=key, external_id=item.external_id, **values)
                db.add(prior)
                stored[item.external_id] = prior
                counts[name]["added"] += 1
            else:
                counts[name]["updated" if apply_fields(prior, values) else "unchanged"] += 1
            prior.received_at = now
        return stored

    event_rows = store(CatalogEvent, events, "events", lambda item: {
        **item.model_dump(mode="json", exclude={"external_id"}), "activity": EVENT_ACTIVITIES[item.category],
    }) if events or sessions else {}
    db.flush()

    def session_fields(item):
        event = event_rows.get(item.event_external_id)
        if event is None:
            return None
        target = place_refs.get(item.place_external_id)
        if item.place_external_id and not target:
            return None
        fields = {
            **item.model_dump(mode="json", exclude={"external_id", "event_external_id", "place_external_id"}),
            "event_id": event.id,
        }
        # A public refresh without venue facts preserves the verified venue already associated with the showtime.
        if "place_external_id" in item.model_fields_set:
            fields["place_id"] = target[1].id if target else None
        if "venue_name" not in item.model_fields_set:
            fields.pop("venue_name")
        if not item.venue_address:
            fields.pop("venue_address")
        return fields

    if sessions:
        store(CatalogSession, sessions, "sessions", session_fields)
