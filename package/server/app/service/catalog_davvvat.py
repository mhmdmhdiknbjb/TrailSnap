"""Read public Davvvat event pages using their published structured metadata."""

import json
import re
import time
from datetime import datetime
from itertools import zip_longest
from urllib.parse import urljoin, urlsplit
from urllib.robotparser import RobotFileParser

import requests

from app.service.catalog_events import published_address, reject, tehran_timezone
from app.service.planner_catalog import normalize

SITE = "https://davvvat.ir"
AGENT = "TrailSnapCatalog"
LISTINGS = (
    "/", "/explore?category=events", "/explore?category=music",
    "/explore?category=workshop", "/explore?category=gallery",
)
EVENT_PATH = re.compile(r"^/event/([a-f0-9]{10})(?:/[^?#]*)?$")
LINK = re.compile(r"""href=["'](/event/[a-f0-9]{10}(?:/[^?#"']*)?)(?:\?[^"']*)?["']""")
FLIGHT = re.compile(r"<script[^>]*>\s*self\.__next_f\.push\((.*?)\)</script>", re.S)
STRUCTURED_SCRIPT = re.compile(r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', re.S | re.I)
CATEGORIES = {
    "workshop": "workshop", "gallery": "exhibition", "performance": "theatre",
    "theater": "theatre", "theatre": "theatre", "music": "music",
}


def relevant_objects(html, marker):
    decoder = json.JSONDecoder()
    for frame in FLIGHT.findall(html):
        try:
            parts = json.loads(frame)
        except ValueError:
            continue
        if len(parts) < 2 or not isinstance(parts[1], str):
            continue
        body = parts[1]
        for match in re.finditer(marker, body):
            try:
                yield decoder.raw_decode(body, match.end() - 1)[0]
            except ValueError:
                continue


def schema_matches(row, key):
    if not isinstance(row, dict) or not row.get("startDate") or not isinstance(row.get("url"), str):
        return False
    url = urlsplit(row["url"])
    match = EVENT_PATH.fullmatch(url.path)
    return url.netloc == "davvvat.ir" and match is not None and match[1] == key


def public_page_data(path, html):
    match = EVENT_PATH.fullmatch(path)
    if not match:
        raise ValueError("Invalid public event path")
    key = match[1]
    metadata = (
        row for row in relevant_objects(html, r'"event":\{')
        if str(row.get("slug", "")).split("/")[0] == key
    )
    event = next(metadata, None)
    structured = list(relevant_objects(html, r'\{(?="@context")'))
    for script in STRUCTURED_SCRIPT.findall(html):
        try:
            decoded = json.loads(script)
        except ValueError:
            continue
        structured.extend(decoded if isinstance(decoded, list) else [decoded])
    schema = next((row for row in structured if schema_matches(row, key)), None)
    return key, event, schema


def public_detail(path, html, now):
    key, event, schema = public_page_data(path, html)
    if not schema:
        # Some pages deliberately omit structured attendance or a schedule.
        if event and (event.get("mode") != "physical" or normalize(event.get("city") or "") != "تهران"):
            return None
        raise ValueError("Public event schedule missing")
    location = schema.get("location") or {}
    if schema.get("eventAttendanceMode", "").rsplit("/", 1)[-1] != "OfflineEventAttendanceMode":
        return None
    event_city = normalize((event or {}).get("city") or "")
    location_city = normalize(location.get("name") or "")
    if (event_city and event_city != "تهران") or (
        not event_city and location_city != "تهران" and not location_city.endswith(" تهران")
    ):
        return None
    if event and (event.get("isPrivate") is True or event.get("status") != "published"):
        return None
    start = datetime.fromisoformat(schema["startDate"])
    end = datetime.fromisoformat(schema["endDate"]) if schema.get("endDate") else None
    if start.tzinfo is None or (end and end.tzinfo is None):
        raise ValueError("Missing timezone on published schedule")
    if start < now:
        return None
    timezone = tehran_timezone()
    if end and (end.astimezone(timezone).date() - start.astimezone(timezone).date()).days > 0:
        # A multi-day listing is not a schedule of individual occurrences.
        return None
    url = urljoin(SITE, path)
    category = CATEGORIES.get((event or {}).get("type"), "city_event")
    record = {"external_id": key, "url": url, "title": schema["name"], "category": category}
    showtime = {
        "external_id": key + "#first", "event_external_id": key, "url": url,
        "starts_at": start.isoformat(), "ends_at": end.isoformat() if end else None,
        "venue_address": published_address(location.get("address")) or published_address((event or {}).get("address")),
    }
    offers = schema.get("offers")
    if schema.get("isAccessibleForFree") is True:
        showtime["price"] = 0
    elif isinstance(offers, dict) and offers.get("priceCurrency") in {"IRR", "IRT"}:
        showtime.update(price=offers.get("price"), price_unit="rial" if offers["priceCurrency"] == "IRR" else "toman")
    if schema.get("eventStatus", "").endswith("/EventCancelled"):
        showtime["sale_status"] = "cancelled"
    elif (event or {}).get("isSoldOut") is True:
        showtime["sale_status"] = "sold_out"
    return record, showtime


def davvvat_snapshot(counts, notes, *, limit=32):
    with requests.Session() as client:
        client.headers.update({"User-Agent": AGENT, "Accept": "text/html"})

        def fetch(path):
            # Restrict navigation to the first-party pages explicitly selected below.
            response = client.get(SITE + path, timeout=(5, 15), allow_redirects=False)
            if response.status_code != 200:
                raise ValueError(f"Davvvat returned HTTP {response.status_code} for {path}")
            return response.content.decode("utf-8")

        robots = fetch("/robots.txt").splitlines()
        if not any(line.strip().lower().startswith("user-agent:") for line in robots):
            raise ValueError("Davvvat robots policy could not be read")
        policy = RobotFileParser()
        policy.parse(robots)

        def allowed(path):
            if not policy.can_fetch(AGENT, SITE + path):
                raise ValueError(f"Davvvat robots policy disallows {path}")
            return fetch(path)

        listing_links = []
        for page in LISTINGS:
            try:
                listing_links.append(list(dict.fromkeys(LINK.findall(allowed(page)))))
            except (ValueError, requests.RequestException) as error:
                reject(counts, notes, "events", page, str(error))
        discoveries = {}
        for batch in zip_longest(*listing_links):
            for path in filter(None, batch):
                discoveries.setdefault(EVENT_PATH.fullmatch(path)[1], path)
        if not discoveries:
            raise ValueError("No Davvvat event links found in public listings")

        now = datetime.now(tehran_timezone())
        events, sessions = [], []
        for key, path in list(discoveries.items())[:limit]:
            time.sleep(.2)
            try:
                result = public_detail(path, allowed(path), now)
            except (KeyError, TypeError, ValueError, requests.RequestException) as error:
                reject(counts, notes, "events", key, str(error))
                continue
            if result:
                record, showtime = result
                events.append(record)
                sessions.append(showtime)
        return {"places": [], "events": events, "sessions": sessions}
