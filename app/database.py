"""SQLite persistence. Only safety events are stored: no frames, no detections, no identities."""
from __future__ import annotations

import logging
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path

from app.config import DB_PATH, EVENT_RETENTION_DAYS

log = logging.getLogger(__name__)

SCHEMA = """
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,
    event_type TEXT NOT NULL,
    severity TEXT NOT NULL,
    track_id INTEGER,
    message TEXT,
    zone_id TEXT,
    zone_name TEXT
);
CREATE INDEX IF NOT EXISTS idx_events_timestamp ON events (timestamp);
"""


@contextmanager
def connect():
    """Open a connection that always commits on success and closes on exit."""
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=10)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db(retention_days: int | None = None) -> None:
    """Create the schema (migrating older files in place) and prune events past the retention window."""
    with connect() as conn:
        conn.executescript(SCHEMA)
        existing = {row["name"] for row in conn.execute("PRAGMA table_info(events)")}
        for column in ("zone_id", "zone_name"):  # databases created before zones were introduced
            if column not in existing:
                conn.execute(f"ALTER TABLE events ADD COLUMN {column} TEXT")
    prune_events(EVENT_RETENTION_DAYS if retention_days is None else retention_days)


def prune_events(days: int) -> int:
    """Delete events older than ``days`` days (0 keeps everything). Returns how many were removed."""
    if days <= 0:
        return 0
    cutoff = (datetime.now() - timedelta(days=days)).isoformat()
    with connect() as conn:
        removed = conn.execute("DELETE FROM events WHERE timestamp < ?", (cutoff,)).rowcount
    if removed:
        log.info("pruned %d events older than %d days", removed, days)
    return removed


def insert_event(timestamp, event_type, severity, track_id, message, zone_id=None, zone_name=None) -> None:
    with connect() as conn:
        conn.execute(
            "INSERT INTO events (timestamp, event_type, severity, track_id, message, zone_id, zone_name) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (timestamp, event_type, severity, track_id, message, zone_id, zone_name),
        )


def get_recent_events(limit: int = 50) -> list[dict]:
    with connect() as conn:
        return [dict(row) for row in conn.execute("SELECT * FROM events ORDER BY id DESC LIMIT ?", (limit,))]


def clear_all_data() -> None:
    with connect() as conn:
        conn.execute("DELETE FROM events")
