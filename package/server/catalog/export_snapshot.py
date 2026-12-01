import argparse
import sqlite3
from contextlib import closing
from pathlib import Path

TABLES = (
    "planner_catalog_sources", "planner_catalog_places", "planner_catalog_events",
    "planner_catalog_place_refs", "planner_catalog_sessions", "planner_catalog_runs",
)


def export_catalog(source: Path, output: Path) -> None:
    if not source.is_file():
        raise FileNotFoundError(source)
    output.touch(exist_ok=False)
    try:
        copy_catalog(source, output)
    except BaseException:
        output.unlink()
        raise


def copy_catalog(source: Path, output: Path) -> None:
    with closing(sqlite3.connect(output, uri=True)) as db, db:
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("ATTACH DATABASE ? AS live", (source.as_uri() + "?mode=ro",))
        db.execute("BEGIN")
        for table in TABLES:
            schema, = db.execute("SELECT sql FROM live.sqlite_schema WHERE name=? AND type='table'", (table,)).fetchone()
            db.execute(schema)
            if table == "planner_catalog_sources":
                db.execute("""
                    INSERT INTO planner_catalog_sources (key, enabled, last_success_at)
                    SELECT key, enabled, last_success_at FROM live.planner_catalog_sources
                """)
            elif table != "planner_catalog_runs":
                db.execute(f"INSERT INTO main.{table} SELECT * FROM live.{table}")
            for (index,) in db.execute(
                "SELECT sql FROM live.sqlite_schema WHERE tbl_name=? AND type='index' AND sql IS NOT NULL", (table,),
            ):
                db.execute(index)

        db.execute("""
            CREATE VIEW catalog_places_with_addresses AS
            WITH single_reference AS (
                SELECT r.place_id, MIN(TRIM(JSON_EXTRACT(r.source_fields,'$.address'))) AS address,
                       GROUP_CONCAT(DISTINCT r.source_key) AS address_sources
                FROM planner_catalog_place_refs r JOIN planner_catalog_sources src ON src.key = r.source_key
                WHERE src.enabled AND NULLIF(TRIM(JSON_EXTRACT(r.source_fields,'$.address')), '') IS NOT NULL
                GROUP BY r.place_id
                HAVING COUNT(DISTINCT TRIM(JSON_EXTRACT(r.source_fields,'$.address'))) = 1
            )
            SELECT p.id,p.name,p.category,p.activity,p.source_key,
                   COALESCE(NULLIF(TRIM(p.address), ''), r.address) AS address,
                   CASE WHEN NULLIF(TRIM(p.address), '') IS NOT NULL THEN p.source_key ELSE r.address_sources END AS address_sources,
                   p.neighborhood,p.latitude,p.longitude,
                   CASE WHEN p.latitude IS NOT NULL AND p.longitude IS NOT NULL
                        THEN 'https://www.openstreetmap.org/?mlat=' || p.latitude || '&mlon=' || p.longitude
                             || '#map=18/' || p.latitude || '/' || p.longitude END AS map_url
            FROM planner_catalog_places p LEFT JOIN single_reference r ON r.place_id = p.id
        """)
        db.execute("""
            CREATE VIEW catalog_sessions_with_addresses AS
            SELECT s.id AS session_id, e.id AS event_id, e.title, e.category, e.source_key,
                   COALESCE(s.venue_name,p.name) AS venue_name,
                   COALESCE(NULLIF(TRIM(s.venue_address), ''), p.address) AS address,
                   p.map_url,
                   DATETIME(s.starts_at,'unixepoch') AS starts_at_utc,
                   s.price_min_toman, s.price_max_toman, e.url AS event_url
            FROM planner_catalog_sessions s JOIN planner_catalog_events e ON e.id = s.event_id
            LEFT JOIN catalog_places_with_addresses p ON p.id = s.place_id
        """)
        db.execute("""
            CREATE VIEW catalog_events_with_addresses AS
            SELECT DISTINCT e.id AS event_id, e.title, e.category, e.source_key,
                            s.venue_name, s.address, e.url AS event_url
            FROM planner_catalog_events e LEFT JOIN catalog_sessions_with_addresses s ON s.event_id = e.id
        """)
        if db.execute("PRAGMA main.foreign_key_check").fetchone():
            raise ValueError("Catalog snapshot has invalid foreign keys")
        if db.execute("PRAGMA main.integrity_check").fetchone() != ("ok",):
            raise ValueError("Catalog snapshot failed integrity check")
        for view in ("catalog_places_with_addresses", "catalog_sessions_with_addresses", "catalog_events_with_addresses"):
            print(view, db.execute(f"SELECT COUNT(*), COUNT(address) FROM {view}").fetchone())
        print(output)


def main() -> None:
    parser = argparse.ArgumentParser(description="Export a public catalog snapshot from a local SQLite database.")
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    export_catalog(args.source.resolve(), args.output.resolve())


if __name__ == "__main__":
    main()
