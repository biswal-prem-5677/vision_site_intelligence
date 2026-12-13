"""Filtering and CSV export for the events page. Pure functions, no Streamlit."""
from __future__ import annotations

import csv
import io

CATEGORIES = {"Zone Entry": "zone_entry_", "Zone Sustained": "zone_sustained_", "Zone Cleared": "zone_cleared_"}
SEVERITIES = ["HIGH", "MEDIUM", "LOW"]
CSV_COLUMNS = ["timestamp", "event_type", "severity", "track_id", "zone_id", "zone_name", "message"]


def filter_events(events: list[dict], severity: str = "All", category: str = "All", search: str = "") -> list[dict]:
    """Keep the events matching every active filter (newest-first order is preserved)."""
    prefix = CATEGORIES.get(category)
    needle = search.strip().lower()
    out = []
    for e in events:
        if severity != "All" and e.get("severity") != severity:
            continue
        if prefix and not str(e.get("event_type", "")).startswith(prefix):
            continue
        if needle and needle not in f"{e.get('message') or ''} {e.get('zone_name') or ''}".lower():
            continue
        out.append(e)
    return out


def _safe_cell(value) -> str:
    """Neutralise spreadsheet formulas (CSV injection): a leading = + - @ would execute in Excel."""
    text = "" if value is None else str(value)
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text


def events_to_csv(events: list[dict]) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(CSV_COLUMNS)
    for e in events:
        writer.writerow([_safe_cell(e.get(c)) for c in CSV_COLUMNS])
    return buffer.getvalue()
