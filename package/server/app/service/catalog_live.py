import logging
import time
from datetime import datetime, timezone
from functools import partial
from threading import Lock
from uuid import uuid4

from sqlalchemy import or_, select, update

from app.db.models.planner_catalog import CatalogImportRun, CatalogSource
from app.db.session import SessionLocal
from app.service.planner_catalog import ensure_source

STALE_SECONDS = 300
POLL_SECONDS = 900
RETRY_SECONDS = 120
LEASE_SECONDS = 1200

logger = logging.getLogger(__name__)


def has_recent_attempt(db, source, now, max_age):
    last = db.execute(
        select(CatalogImportRun.finished_at, CatalogImportRun.outcome)
        .where(CatalogImportRun.source_key == source)
        .order_by(CatalogImportRun.id.desc()).limit(1)
    ).one_or_none()
    if not last:
        return False
    age = max_age if last.outcome == "success" else RETRY_SECONDS
    return now - last.finished_at < age


class CatalogLive:
    def __init__(self, scheduler, refresh):
        self.scheduler = scheduler
        self.refresh = refresh
        self.sources = set()
        self._queued = set()
        self._lock = Lock()

    def in_progress(self, source, row, now):
        with self._lock:
            return source in self._queued or bool(row and row.refresh_until and row.refresh_until > now)

    def request(self, db, *, max_age=STALE_SECONDS):
        now = int(time.time())
        for source in sorted(self.sources):
            row = db.get(CatalogSource, source)
            if (row and not row.enabled) or self.in_progress(source, row, now) or has_recent_attempt(db, source, now, max_age):
                continue
            with self._lock:
                if source in self._queued:
                    continue
                self._queued.add(source)
                submitted = self.scheduler.register_once_job(
                    f"planner_catalog_now_{source}", datetime.now(timezone.utc), partial(self._run_queued, source, max_age),
                )
                if not submitted:
                    self._queued.remove(source)

    def _run_queued(self, source, max_age):
        try:
            self.run(source, max_age=max_age)
        finally:
            with self._lock:
                self._queued.discard(source)

    def run(self, source, *, max_age=STALE_SECONDS):
        token = uuid4().hex
        now = int(time.time())
        claimed = False
        try:
            with SessionLocal.begin() as db:
                ensure_source(db, source)
                claimed = db.execute(
                    update(CatalogSource).where(
                        CatalogSource.key == source, CatalogSource.enabled.is_(True),
                        or_(CatalogSource.refresh_until.is_(None), CatalogSource.refresh_until <= now),
                    ).values(refresh_until=now + LEASE_SECONDS, refresh_token=token)
                ).rowcount
                if not claimed:
                    return
                if has_recent_attempt(db, source, now, max_age):
                    self._clear(db, source, token)
                    claimed = False
                    return
            self.refresh(source)
        except Exception:
            logger.exception("Live catalog refresh failed for %s", source)
        finally:
            if claimed:
                with SessionLocal.begin() as db:
                    self._clear(db, source, token)

    @staticmethod
    def _clear(db, source, token):
        db.execute(update(CatalogSource).where(
            CatalogSource.key == source, CatalogSource.refresh_token == token,
        ).values(refresh_until=None, refresh_token=None))
