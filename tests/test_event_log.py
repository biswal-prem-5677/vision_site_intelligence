from app.services.event_log import CSV_COLUMNS, events_to_csv, filter_events

EVENTS = [
    {"timestamp": "t3", "event_type": "zone_cleared_crane_swing", "severity": "LOW", "track_id": 1, "zone_id": "crane_swing", "zone_name": "Crane Swing Area", "message": "Worker #01 cleared Crane Swing Area"},
    {"timestamp": "t2", "event_type": "zone_sustained_crane_swing", "severity": "HIGH", "track_id": 1, "zone_id": "crane_swing", "zone_name": "Crane Swing Area", "message": "Worker #01 still inside Crane Swing Area"},
    {"timestamp": "t1", "event_type": "zone_entry_equipment_operating", "severity": "MEDIUM", "track_id": 2, "zone_id": "equipment_operating", "zone_name": "Equipment Operating Area", "message": "Worker #02 entered Equipment Operating Area"},
]


def test_no_filters_returns_everything_in_order():
    assert filter_events(EVENTS) == EVENTS


def test_severity_filter():
    assert [e["timestamp"] for e in filter_events(EVENTS, severity="HIGH")] == ["t2"]


def test_category_filter_uses_the_event_type(  ):
    assert [e["timestamp"] for e in filter_events(EVENTS, category="Zone Entry")] == ["t1"]
    assert [e["timestamp"] for e in filter_events(EVENTS, category="Zone Cleared")] == ["t3"]


def test_search_matches_message_and_zone_name_case_insensitively():
    assert len(filter_events(EVENTS, search="  crane ")) == 2
    assert len(filter_events(EVENTS, search="OPERATING")) == 1


def test_filters_combine():
    assert filter_events(EVENTS, severity="LOW", category="Zone Sustained") == []


def test_csv_has_a_header_and_one_row_per_event():
    lines = events_to_csv(EVENTS).strip().split("\n")
    assert lines[0] == ",".join(CSV_COLUMNS) and len(lines) == 4


def test_csv_neutralises_spreadsheet_formulas():
    evil = [{**EVENTS[0], "zone_name": "=HYPERLINK(\"http://evil\")", "message": "+cmd", "track_id": None}]
    out = events_to_csv(evil)
    assert "'=HYPERLINK" in out and "'+cmd" in out


def test_csv_quotes_commas_and_newlines():
    import csv, io
    row = [{**EVENTS[0], "message": 'a, "quoted"\nline'}]
    parsed = list(csv.DictReader(io.StringIO(events_to_csv(row))))
    assert parsed[0]["message"] == 'a, "quoted"\nline'
