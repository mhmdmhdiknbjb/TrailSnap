import csv
import hashlib
import json

from pydantic import ValidationError

from app.schemas.planner_catalog import PlaceInput
from app.service.planner_catalog import normalize

# The 22 municipal districts, as OpenStreetMap administrative relations.
DISTRICTS = (
    6728830, 6728896, 6728897, 6728863, 6729507, 6729037, 6729036, 6729035,
    6729508, 6729501, 6729111, 6729112, 6729034, 6729033, 6729032, 6729110,
    6729502, 6729503, 6729109, 6729031, 6729505, 6729506,
)
OSM_CATEGORIES = {
    ("amenity", "cafe"): "cafe", ("amenity", "restaurant"): "restaurant",
    ("amenity", "fast_food"): "restaurant", ("amenity", "food_court"): "restaurant",
    ("amenity", "cinema"): "cinema", ("amenity", "theatre"): "theatre",
    ("amenity", "arts_centre"): "gallery", ("tourism", "gallery"): "gallery",
    ("tourism", "museum"): "museum", ("tourism", "attraction"): "attraction",
    ("tourism", "viewpoint"): "attraction", ("tourism", "zoo"): "recreation",
    ("tourism", "theme_park"): "recreation", ("leisure", "amusement_arcade"): "recreation",
    ("leisure", "escape_game"): "recreation", ("leisure", "bowling_alley"): "recreation",
    ("leisure", "water_park"): "recreation",
    ("leisure", "park"): "park", ("leisure", "garden"): "park",
    ("leisure", "nature_reserve"): "park", ("leisure", "sports_centre"): "sports",
    ("leisure", "fitness_centre"): "sports", ("leisure", "stadium"): "sports",
    ("leisure", "pitch"): "sports", ("leisure", "swimming_pool"): "sports",
}


def municipal_boundary(districts):
    from shapely import make_valid, union_all

    missing = set(DISTRICTS) - set(districts)
    if missing:
        raise ValueError(f"Missing Tehran municipal boundary relations: {sorted(missing)}")
    geometry = union_all([make_valid(districts[id_]) for id_ in DISTRICTS])
    if geometry.is_empty or geometry.geom_type not in {"Polygon", "MultiPolygon"}:
        raise ValueError("Invalid Tehran municipal polygon")
    return geometry


def read_boundary(path):
    from shapely.geometry import shape

    document = json.loads(path.read_text(encoding="utf-8-sig"))
    return municipal_boundary({
        abs(int(row["properties"]["osm_id"])): shape(row["geometry"])
        for row in document["features"]
    })


def osm_places(path, boundary_path, counts, notes):
    import osmium
    from shapely import Point, STRtree, from_wkb, make_valid, prepare

    boundary = read_boundary(boundary_path) if boundary_path else None
    reader = osmium.FileProcessor(str(path)).with_locations("flex_mem").with_areas()
    reader.with_filter(osmium.filter.EntityFilter(osmium.osm.NODE | osmium.osm.AREA))
    reader.with_filter(osmium.filter.KeyFilter("amenity", "tourism", "leisure", "boundary", "addr:full", "addr:housenumber"))
    factory = osmium.geom.WKBFactory()
    districts = {}
    candidates = []
    addressed_buildings = []
    for obj in reader:
        tags = obj.tags
        is_area = obj.is_area()
        kind = ("way" if obj.from_way() else "relation") if is_area else "node"
        id_ = obj.orig_id() if is_area else obj.id
        category = next((OSM_CATEGORIES[(key, value)] for key in ("amenity", "tourism", "leisure")
                         if (value := tags.get(key)) and (key, value) in OSM_CATEGORIES), None)
        name = tags.get("name:fa") or tags.get("name") or tags.get("name:en")
        is_district = boundary is None and kind == "relation" and id_ in DISTRICTS
        complete_address = tags.get("addr:full")
        if not complete_address and tags.get("addr:street") and tags.get("addr:housenumber"):
            complete_address = f"{tags['addr:street']}، {tags['addr:housenumber']}"
        is_addressed_building = is_area and tags.get("building") not in (None, "no") and complete_address
        is_place = bool(name and category)
        if not (is_district or is_addressed_building or is_place):
            continue
        try:
            if is_area:
                geometry = from_wkb(bytes.fromhex(factory.create_multipolygon(obj)))
                if is_district:
                    districts[id_] = geometry
                    continue
                geometry = make_valid(geometry)
                point = geometry.representative_point()
            else:
                point = Point(obj.lon, obj.lat)
            # Cheap prefilter only. The final inclusion test uses all 22 districts.
            if not (50.9 < point.x < 52 and 35.4 < point.y < 36.1):
                continue
        except (RuntimeError, ValueError):
            continue
        if is_addressed_building:
            addressed_buildings.append((geometry, complete_address, f"https://www.openstreetmap.org/{kind}/{id_}"))
        if not is_place:
            continue
        raw_names = (tags.get("name"), tags.get("name:en"), tags.get("alt_name"), tags.get("old_name"))
        aliases = list(dict.fromkeys(text.strip() for raw in raw_names if raw for text in raw.split(";") if text.strip() and text.strip() != name))
        address = "، ".join(dict.fromkeys(value for key in ("addr:full", "addr:street", "addr:place", "addr:housenumber") if (value := tags.get(key)))) or None
        candidates.append((point, {
            "external_id": f"{kind}/{id_}", "url": f"https://www.openstreetmap.org/{kind}/{id_}",
            "name": name, "alternate_names": aliases, "category": category, "address": address,
            "neighborhood": tags.get("addr:neighbourhood") or tags.get("addr:suburb"),
            "latitude": point.y, "longitude": point.x, "opening_hours": tags.get("opening_hours"),
        }))
    if boundary is None:
        boundary = municipal_boundary(districts)
    prepare(boundary)
    building_index = STRtree([geometry for geometry, _, _ in addressed_buildings])
    places = []
    for point, payload in candidates:
        if not boundary.covers(point):
            continue
        if not payload["address"] and payload["external_id"].startswith("node/"):
            matches = {
                normalize(address): (address, reference)
                for idx in building_index.query(point, predicate="within")
                for _, address, reference in [addressed_buildings[idx]]
            }
            if len(matches) == 1:
                payload["address"], payload["address_reference"] = next(iter(matches.values()))
        try:
            places.append(PlaceInput.model_validate(payload))
        except ValidationError:
            counts["places"]["rejected"] += 1
            if len(notes) < 30:
                notes.append(f"Invalid OSM place {payload['external_id']}")
    if not places:
        raise ValueError("No classified places inside the Tehran municipal boundary")
    return places, [], []


def irtourism_places(path, counts, notes):
    csv.field_size_limit(32 * 1024 * 1024)
    places = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        fields = set(reader.fieldnames or [])
        name_field = next((field for field in ("attraction", "name", "title", "place_name") if field in fields), None)
        if "city" not in fields or not name_field:
            raise ValueError(f"Unexpected IRTourism CSV columns: {sorted(fields)}")
        for row in reader:
            if normalize(row.get("city") or "") not in {"تهران", "tehran"}:
                continue
            name, address = row.get(name_field) or "", row.get("address") or None
            url = next((row[field] for field in ("url", "link", "source_url") if row.get(field)), None)
            id_ = row.get("Index") or row.get("id") or row.get("external_id") or hashlib.sha256(
                (url or f"{normalize(name)}|{normalize(address or '')}").encode()
            ).hexdigest()
            try:
                places.append(PlaceInput(external_id=id_, url=url, name=name, address=address, category="attraction"))
            except ValidationError:
                counts["places"]["rejected"] += 1
                if len(notes) < 30:
                    notes.append(f"Invalid IRTourism place {id_}")
    if not places:
        raise ValueError("No Tehran places found in IRTourism CSV")
    return places, [], []
