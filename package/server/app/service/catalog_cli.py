import argparse
import json
import logging
import os
from datetime import datetime, timedelta, timezone
from functools import partial
from pathlib import Path
from tempfile import NamedTemporaryFile

from sqlalchemy import update

from app.db.models.planner_catalog import CatalogSource
from app.db.session import SessionLocal
from app.service.catalog_davvvat import davvvat_snapshot
from app.service.catalog_events import event_file, event_rows, mcp_snapshot
from app.service.catalog_live import CatalogLive, POLL_SECONDS
from app.service.catalog_osm import irtourism_places, osm_places
from app.service.planner_catalog import SOURCES, ensure_source, run_import

logger = logging.getLogger(__name__)
DOWNLOADS = {
    "geofabrik": "https://download.geofabrik.de/asia/iran/iran-latest.osm.pbf",
    "irtourism": (
        "https://huggingface.co/datasets/parsi-ai-nlpclass/IRTourism/"
        "resolve/3537323177dee14debc511b96cf4b889fdc3db9e/cleared_csv.csv"
    ),
}
EVENT_SOURCES = ("davvvat", "tiwall", "cinematicket")


def setting(source, suffix):
    return os.getenv(f"PLANNER_CATALOG_{source.upper()}_{suffix}")


def download_source(url, path):
    import requests

    scratch = None
    try:
        with requests.get(url, stream=True, timeout=(15, 60)) as response:
            response.raise_for_status()
            with NamedTemporaryFile(dir=path.parent, delete=False) as target:
                scratch = Path(target.name)
                for chunk in response.iter_content(chunk_size=256 * 1024):
                    target.write(chunk)
            scratch.replace(path)
    finally:
        if scratch is not None:
            scratch.unlink(missing_ok=True)


def refresh(source, *, path=None, boundary=None, download=False, days=7):
    def load(counts, notes):
        nonlocal path, boundary
        path = path or setting(source, "FILE")
        boundary = boundary or setting(source, "BOUNDARY")
        if path:
            path = Path(path)
        if boundary:
            boundary = Path(boundary)
        if download:
            if source not in DOWNLOADS or path is None:
                raise ValueError("Downloading requires a supported public source and --file")
            download_source(DOWNLOADS[source], path)
        if source == "geofabrik" and path:
            return osm_places(path, boundary, counts, notes)
        if source == "irtourism" and path:
            return irtourism_places(path, counts, notes)
        if source in {"davvvat", "tiwall", "cinematicket"} and path:
            return event_file(path, source, counts, notes)
        if source == "davvvat":
            return event_rows(davvvat_snapshot(counts, notes), counts, notes)
        if source in {"tiwall", "cinematicket"}:
            command = setting(source, "MCP_COMMAND")
            if setting(source, "MCP_AUTHORIZED") != "1" or not command:
                raise ValueError("MCP access and permission must be configured for this connector")
            command = json.loads(command)
            if not isinstance(command, list) or not command or any(not isinstance(arg, str) or not arg for arg in command):
                raise ValueError("MCP command must be a nonempty JSON array of executable and arguments")
            return event_rows(mcp_snapshot(source, command, days), counts, notes)
        raise ValueError("This source requires a local file")

    return run_import(source, load)


def scheduled_refresh(source):
    try:
        logger.info("Catalog import %s", refresh(source, download=setting(source, "DOWNLOAD") == "1"))
    except Exception:
        logger.exception("Catalog refresh failed for %s", source)


def register_catalog_jobs(scheduler):
    live = CatalogLive(scheduler, scheduled_refresh)
    for source in SOURCES:
        cron = setting(source, "CRON")
        if cron is not None and (not cron or cron.lower() == "off"):
            continue
        if source not in EVENT_SOURCES:
            if cron:
                scheduler.register_cron_job(f"planner_catalog_{source}", cron, partial(scheduled_refresh, source))
            continue
        has_input = source == "davvvat" or setting(source, "FILE") or (
            setting(source, "MCP_AUTHORIZED") == "1" and setting(source, "MCP_COMMAND")
        )
        if not has_input:
            continue
        callback = partial(live.run, source)
        if cron:
            scheduler.register_cron_job(f"planner_catalog_{source}", cron, callback)
        else:
            scheduler.register_interval_job(
                f"planner_catalog_{source}", POLL_SECONDS, callback,
                next_run_time=datetime.now(timezone.utc) + timedelta(seconds=2 + EVENT_SOURCES.index(source) * 5),
            )
        live.sources.add(source)
    return live


def main():
    parser = argparse.ArgumentParser(description="Maintain the Tehran planner catalog")
    commands = parser.add_subparsers(dest="action", required=True)
    importer = commands.add_parser("import")
    importer.add_argument("source", choices=SOURCES)
    importer.add_argument("--file", type=Path)
    importer.add_argument("--boundary", type=Path)
    importer.add_argument("--download", action="store_true")
    importer.add_argument("--days", type=int, choices=range(1, 15), default=7)
    for action in ("enable", "disable"):
        commands.add_parser(action).add_argument("source", choices=SOURCES)
    args = parser.parse_args()
    if args.action == "import":
        print(json.dumps(refresh(args.source, path=args.file, boundary=args.boundary, download=args.download,
                                 days=args.days), ensure_ascii=False))
    else:
        with SessionLocal.begin() as db:
            ensure_source(db, args.source)
            db.execute(update(CatalogSource).where(CatalogSource.key == args.source)
                       .values(enabled=args.action == "enable"))


if __name__ == "__main__":
    main()
