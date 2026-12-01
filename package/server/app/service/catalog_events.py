import asyncio
import csv
import hashlib
import json
import re
from collections import Counter
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from functools import lru_cache
from urllib.parse import quote
from zoneinfo import ZoneInfo

from app.schemas.planner_catalog import EventInput, PlaceInput, SessionInput
from app.service.planner_catalog import TRANSLATION, normalize

TEHRAN_NAMES = {"تهران", "tehran"}
CLOCK = re.compile(r"(?<!\d)([01]?\d|2[0-3])[:٫]([0-5]\d)(?!\d)")


def published_clocks(value):
    text = str(value or "").translate(TRANSLATION)
    return [f"{int(hour):02}:{minute}" for hour, minute in CLOCK.findall(text)]


def published_address(value):
    if isinstance(value, str):
        value = value.strip()
        return value if value and value not in {"-", "—", "null", "$undefined", "undefined"} else None
    if isinstance(value, dict):
        street = published_address(value.get("streetAddress"))
        if street:
            parts = (street, published_address(value.get("addressLocality")))
            return "، ".join(dict.fromkeys(part for part in parts if part))
    return None


@lru_cache(maxsize=1)
def tehran_timezone():
    return ZoneInfo("Asia/Tehran")


def tehran_timestamp(value, calendar="gregorian"):
    if not isinstance(value, str):
        raise ValueError("A published session time is required")
    value = value.strip().translate(TRANSLATION)
    if calendar == "jalali":
        from jdatetime import date as jalali_date

        match = re.fullmatch(r"(\d{4})[-/](\d{1,2})[-/](\d{1,2})[T ](\d{1,2}:\d{2}(?::\d{2})?)", value)
        if not match:
            raise ValueError("A full Jalali date and time is required")
        year, month, day, clock = match.groups()
        local = jalali_date(int(year), int(month), int(day)).togregorian()
        hour, minute, *seconds = map(int, clock.split(":"))
        parsed = datetime.combine(local, time(hour, minute, seconds[0] if seconds else 0))
    elif calendar == "gregorian":
        if not re.search(r"[T ]\d{2}:\d{2}", value):
            raise ValueError("A full Gregorian date and time is required")
        parsed = datetime.fromisoformat(value)
    else:
        raise ValueError("Unknown input calendar")
    return int((parsed if parsed.tzinfo else parsed.replace(tzinfo=tehran_timezone())).timestamp())


def day_bounds(day: date):
    tz = tehran_timezone()
    return tuple(int(datetime.combine(local, time.min, tz).timestamp()) for local in (day, day + timedelta(days=1)))


def parse_price(value, unit):
    if value is None or value == "":
        return None
    digits = str(value).strip().translate(TRANSLATION).replace("٬", "").replace(",", "")
    if not re.fullmatch(r"\d+", digits) or unit not in {"toman", "rial"}:
        raise ValueError("Price must be a nonnegative amount in toman or rial")
    result = Decimal(digits) / (10 if unit == "rial" else 1)
    if result != result.to_integral_value():
        raise ValueError("Price cannot be expressed as a whole toman")
    return int(result)


def add_record(rows, model, item, counts, notes, section):
    try:
        record = model.model_validate(item)
        if record.external_id in rows and rows[record.external_id] != record:
            raise ValueError("Conflicting records for the same source ID")
        rows[record.external_id] = record
    except ValueError as error:
        reject(counts, notes, section, item.get("external_id"), type(error).__name__)


def reject(counts, notes, section, id_, reason):
    counts[section]["rejected"] += 1
    if len(notes) < 30:
        notes.append(f"{section} {id_}: {reason}")


def session_record(row):
    row = dict(row)
    calendar = row.pop("calendar", "gregorian")
    row["starts_at"] = tehran_timestamp(row["starts_at"], calendar)
    row["ends_at"] = tehran_timestamp(row["ends_at"], calendar) if row.get("ends_at") else None
    unit = row.pop("price_unit", "toman")
    exact = row.pop("price", None)
    if exact is not None and exact != "":
        if row.get("price_min") not in (None, "") or row.get("price_max") not in (None, ""):
            raise ValueError("Use either a flat price or a range")
        row["price_min"] = row["price_max"] = exact
    row["price_min_toman"] = parse_price(row.pop("price_min", None), unit)
    row["price_max_toman"] = parse_price(row.pop("price_max", None), unit)
    return row


def davvvat_csv(path):
    events, sessions = [], []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        required = {"city", "event_id", "title", "category", "source_url"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("Missing Davvvat CSV columns")
        for row in reader:
            events.append({
                "city": row["city"], "external_id": row["event_id"], "title": row["title"],
                "category": row["category"], "url": row["source_url"],
            })
            if row.get("session_id") or row.get("starts_at"):
                details = ("venue_name", "venue_address", "starts_at", "ends_at", "calendar", "price_unit",
                           "price", "price_min", "price_max", "sale_status", "ticket_url")
                sessions.append({
                    **{key: row[key] for key in details if row.get(key)},
                    "city": row["city"], "external_id": row.get("session_id"),
                    "event_external_id": row["event_id"], "url": row["source_url"],
                })
    return {"places": [], "events": events, "sessions": sessions}


def event_file(path, source, counts, notes):
    if source == "davvvat" and path.suffix.lower() == ".csv":
        document = davvvat_csv(path)
    else:
        document = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(document, dict) or not ({"places", "events", "sessions"} & document.keys()):
        raise ValueError("Expected a catalog snapshot")
    return event_rows(document, counts, notes, verify_city=True)


def event_rows(document, counts, notes, *, verify_city=False):
    result = []
    for section, model in [("places", PlaceInput), ("events", EventInput), ("sessions", SessionInput)]:
        rows = {}
        for input_row in document.get(section, []):
            row = dict(input_row)
            if verify_city:
                city = normalize(row.pop("city", ""))
                if city not in TEHRAN_NAMES or row.pop("online", False) is not False:
                    reject(counts, notes, section, row.get("external_id"), "Expected an in-person Tehran record")
                    continue
            if section == "sessions":
                try:
                    row = session_record(row)
                except (ValueError, KeyError, AttributeError) as error:
                    reject(counts, notes, section, row.get("external_id"), type(error).__name__)
                    continue
            add_record(rows, model, row, counts, notes, section)
        result.append(list(rows.values()))
    return tuple(result)


async def tiwall_snapshot(call, first, last):
    result = {"places": [], "events": [], "sessions": []}
    venues = {}
    offset = 0
    while True:
        filters = {"category": "theater", "city": "تهران"}
        listings = await call("tw_events", {**filters, "from_day": first.isoformat(),
                                            "to_day": last.isoformat(), "limit": 60, "offset": offset})
        fallback = offset == 0 and listings["total"] == 0
        if fallback:
            # The upstream date filter can return an empty list for active shows.
            # Check a bounded recent batch against their own published session dates.
            listings = await call("tw_events", {**filters, "order": "recent", "limit": 24})
        for card in listings["events"]:
            slug = card["slug"]
            showtimes = await call("tw_sessions", {"slug": slug})
            selected = [session for session in showtimes["sessions"] if first.isoformat() <= session["date"] <= last.isoformat()]
            if not selected:
                continue
            detail = await call("tw_event", {"slug": slug})
            venue = detail.get("venue") or card.get("venue")
            if not venue:
                continue
            venue_slug = detail.get("venue_slug")
            address = published_address(detail.get("address"))
            venue_id = f"venue/{venue_slug}" if venue_slug else None
            if not venue_id and address:
                location_key = f"{normalize(venue)}|{normalize(address)}"
                venue_id = f"venue/address-{hashlib.sha256(location_key.encode()).hexdigest()}"
            if venue_id:
                fields = {
                    "external_id": venue_id, "name": venue, "category": "theatre",
                    "address": address,
                    "latitude": detail.get("lat"), "longitude": detail.get("lng"),
                    "url": f"https://www.tiwall.com/{venue_slug.lstrip('/')}" if venue_slug else None,
                }
                known = venues.setdefault(venue_id, fields)
                for key, value in fields.items():
                    if known.get(key) is None:
                        known[key] = value
            result["events"].append({
                "external_id": slug, "title": detail.get("title") or card["title"],
                "category": "theatre", "url": detail["url"],
            })
            price = showtimes.get("price", {}) if len(showtimes["sessions"]) == 1 else {}
            day_counts = Counter(session["date"] for session in selected)
            default_clocks = published_clocks(detail.get("time_and_duration"))
            explicit_clocks = {clock for session in selected for clock in published_clocks(session.get("label"))[:1]}
            default_clock = default_clocks[0] if len(default_clocks) == 1 and not (explicit_clocks - set(default_clocks)) else None
            for session in selected:
                clocks = published_clocks(session.get("label"))
                clock = clocks[0] if clocks else default_clock if day_counts[session["date"]] == 1 else None
                starts_at = f"{session['date']}T{clock}" if clock else None
                result["sessions"].append({
                    "external_id": str(session["id"]), "event_external_id": slug, "place_external_id": venue_id,
                    "venue_name": venue, "venue_address": address, "starts_at": starts_at,
                    "sale_status": "sold_out" if session.get("sold_out") else None,
                    "price_min": session.get("price_min", price.get("price_min")),
                    "price_max": session.get("price_max", price.get("price_max")),
                    "url": showtimes.get("buy_page"), "ticket_url": showtimes.get("buy_page"),
                })
        offset += len(listings["events"])
        if fallback or offset >= listings["total"]:
            break
        if not listings["events"]:
            raise ValueError("Tiwall pagination ended before its reported total")
    result["places"] = list(venues.values())
    return result


async def cinematicket_snapshot(call, first, last):
    cities = await call("ct_cities", {})
    city_id, = [row["id"] for row in cities["cities"] if normalize(row["name"]) in TEHRAN_NAMES]
    cinema_list = await call("ct_cinemas", {"city_id": city_id, "limit": 100})
    if cinema_list["total"] > len(cinema_list["cinemas"]):
        raise ValueError("Cinematicket cinema list is truncated")
    cinema_ids = {row["id"] for row in cinema_list["cinemas"]}
    cinema_addresses = {row["id"]: published_address(row.get("address")) for row in cinema_list["cinemas"]}
    places = [{
        "external_id": f"cinema/{row['id']}", "name": row["name"], "category": "cinema",
        "address": cinema_addresses[row["id"]], "latitude": row.get("lat"), "longitude": row.get("lng"),
        "url": f"https://cinematicket.org/cinema/detail/{row['id']}",
    } for row in cinema_list["cinemas"]]
    events, sessions = [], []
    feed = await call("ct_now_showing", {"limit": 25})
    film_ids = {
        row["id"] for category in feed["categories"] if category["category_id"] in {155, 156}
        for row in category["films"]
    }
    for film_id in sorted(film_ids):
        detail = await call("ct_film", {"film_id": film_id})
        days = detail.get("screening", {}).get("days", [])
        added = False
        for day in days:
            if not first.isoformat() <= day <= last.isoformat():
                continue
            showtimes = await call("ct_showtimes", {"film_id": film_id, "city_id": city_id, "date": day, "limit": 60})
            if showtimes["cinemas_found"] > len(showtimes["cinemas"]):
                raise ValueError("Cinematicket showtime list is truncated")
            for cinema in showtimes["cinemas"]:
                if cinema["cinema_id"] not in cinema_ids:
                    continue
                for hall in cinema["halls"]:
                    for row in hall["sessions"]:
                        added = True
                        sessions.append({
                            "external_id": str(row["session_id"]), "event_external_id": str(film_id),
                            "place_external_id": f"cinema/{cinema['cinema_id']}",
                            "venue_name": "، ".join(filter(None, [cinema["cinema"], hall.get("hall")])),
                            "venue_address": published_address(cinema.get("address")) or cinema_addresses[cinema["cinema_id"]],
                            "starts_at": f"{day}T{row['time']}", "url": detail["url"],
                            "price_min": row.get("price_min"), "price_max": row.get("price_max"),
                            "sale_status": {True: "on_sale", False: "closed"}.get(row.get("can_order")),
                        })
        if added:
            events.append({"external_id": str(film_id), "title": detail["name"], "category": "film", "url": detail["url"]})
    return {"places": places, "events": events, "sessions": sessions}


def mcp_snapshot(source, command, days):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    async def download():
        settings = StdioServerParameters(command=command[0], args=command[1:])
        async with asyncio.timeout(900), stdio_client(settings) as (read, write):
            async with ClientSession(read, write) as client:
                await asyncio.wait_for(client.initialize(), timeout=45)

                async def call(tool, arguments):
                    response = (await asyncio.wait_for(client.call_tool(tool, arguments), timeout=45)).model_dump(by_alias=True)
                    messages = [block["text"] for block in response.get("content") or [] if block["type"] == "text"]
                    if response.get("isError"):
                        detail = messages[0] if messages else ""
                        raise RuntimeError(f"MCP tool {tool} failed: {detail[:300]}")
                    payload = response.get("structuredContent")
                    if payload is None and messages:
                        payload = json.loads(messages[0])
                    if not isinstance(payload, dict):
                        raise ValueError(f"MCP tool {tool} did not return a JSON object")
                    return payload

                first = datetime.now(tehran_timezone()).date()
                last = first + timedelta(days=days - 1)
                adapter = tiwall_snapshot if source == "tiwall" else cinematicket_snapshot
                return await adapter(call, first, last)

    return asyncio.run(download())
