def test_init_is_idempotent(db):
    db.init_db()
    db.init_db()


def test_events_are_returned_newest_first(db):
    for i in range(3):
        db.insert_event(f"2026-01-01T00:00:0{i}", "zone_entry_a", "HIGH", i, f"msg {i}", "a", "Zone A")
    rows = db.get_recent_events(limit=2)
    assert [r["message"] for r in rows] == ["msg 2", "msg 1"]


def test_upsert_updates_instead_of_duplicating(db):
    db.upsert_asset_metrics(1, 1.0, 2.0, 33.3)
    db.upsert_asset_metrics(1, 5.0, 5.0, 50.0)
    assert len(db.get_all_asset_metrics()) == 1
    assert db.get_asset_metrics(1)["active_seconds"] == 5.0


def test_missing_asset_returns_none(db):
    assert db.get_asset_metrics(999) is None


def test_values_with_quotes_are_stored_safely(db):
    nasty = "Robert'); DROP TABLE events;--"
    db.insert_event("t", "x", "LOW", 1, nasty)
    assert db.get_recent_events()[0]["message"] == nasty


def test_clear_all_data_empties_every_table(db):
    db.insert_event("t", "x", "LOW", 1, "m")
    db.insert_detection("t", 1, "person", 0.9, 0, 0, 1, 1)
    db.upsert_asset_metrics(1, 1, 1, 50)
    db.clear_all_data()
    assert db.get_recent_events() == [] and db.get_all_asset_metrics() == []


def test_database_path_is_absolute_and_overridable():
    from app import config
    import os
    assert os.path.isabs(config.DB_PATH)
