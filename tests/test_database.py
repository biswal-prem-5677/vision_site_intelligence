import sqlite3
from datetime import datetime, timedelta

from app import config


def test_init_is_idempotent(db):
    db.init_db()
    db.init_db()


def test_events_are_returned_newest_first(db):
    for i in range(3):
        db.insert_event(f"2099-01-01T00:00:0{i}", "zone_entry_a", "HIGH", i, f"msg {i}", "a", "Zone A")
    assert [r["message"] for r in db.get_recent_events(limit=2)] == ["msg 2", "msg 1"]


def test_values_with_quotes_are_stored_safely(db):
    nasty = "Robert'); DROP TABLE events;--"
    db.insert_event(datetime.now().isoformat(), "x", "LOW", 1, nasty)
    assert db.get_recent_events()[0]["message"] == nasty


def test_clear_all_data_empties_the_log(db):
    db.insert_event(datetime.now().isoformat(), "x", "LOW", 1, "m")
    db.clear_all_data()
    assert db.get_recent_events() == []


def test_only_events_are_stored_never_detections_or_frames(db):
    with db.connect() as conn:
        tables = {r["name"] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
    assert tables == {"events"}


def test_old_events_are_pruned_by_retention(db):
    old = (datetime.now() - timedelta(days=40)).isoformat()
    db.insert_event(old, "zone_entry_a", "HIGH", 1, "ancient")
    db.insert_event(datetime.now().isoformat(), "zone_entry_a", "HIGH", 2, "fresh")
    assert db.prune_events(30) == 1
    assert [e["message"] for e in db.get_recent_events()] == ["fresh"]


def test_retention_zero_keeps_everything(db):
    db.insert_event((datetime.now() - timedelta(days=4000)).isoformat(), "x", "LOW", 1, "keep")
    assert db.prune_events(0) == 0 and len(db.get_recent_events()) == 1


def test_init_applies_the_retention_window(db):
    db.insert_event((datetime.now() - timedelta(days=90)).isoformat(), "x", "LOW", 1, "old")
    db.init_db(retention_days=30)
    assert db.get_recent_events() == []


def test_databases_from_before_zones_are_migrated_in_place(db, tmp_path, monkeypatch):
    legacy = tmp_path / "legacy.db"
    conn = sqlite3.connect(legacy)
    conn.execute("CREATE TABLE events (id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT NOT NULL, event_type TEXT NOT NULL, severity TEXT NOT NULL, track_id INTEGER, message TEXT)")
    conn.execute("INSERT INTO events (timestamp, event_type, severity, track_id, message) VALUES (?, 'x', 'LOW', 1, 'from the old version')", (datetime.now().isoformat(),))
    conn.commit(); conn.close()
    from app import database
    monkeypatch.setattr(database, "DB_PATH", str(legacy))
    database.init_db()
    rows = database.get_recent_events()
    assert rows[0]["message"] == "from the old version" and "zone_id" in rows[0] and "zone_name" in rows[0]


def test_database_path_is_absolute():
    import os
    assert os.path.isabs(config.DB_PATH)
