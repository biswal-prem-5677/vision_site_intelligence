import pytest

from app.config import SAFETY_ZONES, SUSTAINED_VIOLATION_INTERVAL
from app.services.safety_engine import check_safety, flush_events, point_in_polygon
from tests.conftest import make_obj

W, H = 640, 480
# Centre of the "Crane Swing Area" zone ((0.1,0.1)-(0.45,0.45)) in pixels
IN_CRANE = (0.27 * W, 0.27 * H)
OUTSIDE = (0.5 * W, 0.5 * H)


@pytest.mark.parametrize("x,y,expected", [(0.5, 0.5, True), (0.1, 0.1, False), (1.5, 0.5, False), (0.5, -0.1, False), (0.79, 0.21, True)])
def test_point_in_square(x, y, expected):
    assert point_in_polygon(x, y, [(0.2, 0.2), (0.8, 0.2), (0.8, 0.8), (0.2, 0.8)]) is expected


def test_point_in_concave_polygon():
    l_shape = [(0, 0), (1, 0), (1, 0.4), (0.4, 0.4), (0.4, 1), (0, 1)]
    assert point_in_polygon(0.2, 0.8, l_shape)         # inside the vertical arm
    assert point_in_polygon(0.8, 0.2, l_shape)         # inside the horizontal arm
    assert not point_in_polygon(0.8, 0.8, l_shape)     # inside the notch


def test_worker_entering_a_zone_raises_one_entry_event():
    person = make_obj(1, "person", *IN_CRANE)
    events, workers, zones = check_safety([person], W, H, now=0.0)
    assert workers == 1 and zones == 1
    assert [e.event_type for e in events] == ["zone_entry_crane_swing"]
    assert events[0].severity == "HIGH" and "Worker #01" in events[0].message


def test_vehicles_are_not_reported_as_worker_violations():
    """Regression: a truck inside a zone used to be reported as 'Worker #xx entered ...'."""
    truck = make_obj(2, "truck", *IN_CRANE)
    events, workers, zones = check_safety([truck], W, H, now=0.0)
    assert events == [] and workers == 0 and zones == 0
    assert truck.in_zone is False


def test_event_lifecycle_entry_sustained_cleared():
    person = make_obj(1, "person", *IN_CRANE)
    types = lambda evs: [e.event_type for e in evs]
    assert types(check_safety([person], W, H, 0.0)[0]) == ["zone_entry_crane_swing"]
    assert check_safety([person], W, H, 1.0)[0] == []                                   # cooldown: no spam
    sustained = check_safety([person], W, H, SUSTAINED_VIOLATION_INTERVAL)[0]
    assert types(sustained) == ["zone_sustained_crane_swing"]
    person.cx, person.cy = OUTSIDE
    cleared = check_safety([person], W, H, 10.0)[0]
    assert types(cleared) == ["zone_cleared_crane_swing"] and cleared[0].severity == "LOW"
    assert person.active_zone_states == {} and person.in_zone is False


def test_disabled_zone_is_ignored():
    zones = [dict(z, enabled=False) for z in SAFETY_ZONES]
    events, workers, _ = check_safety([make_obj(1, "person", *IN_CRANE)], W, H, 0.0, zones=zones)
    assert events == [] and workers == 0


def test_overlapping_zones_count_the_worker_once():
    square = [(0, 0), (1, 0), (1, 1), (0, 1)]
    zones = [{"id": "a", "name": "A", "polygon": square}, {"id": "b", "name": "B", "polygon": square}]
    events, workers, zone_hits = check_safety([make_obj(1, "person", 300, 200)], W, H, 0.0, zones=zones)
    assert workers == 1 and zone_hits == 2 and len(events) == 2


def test_flush_events_persists_to_the_database(db):
    events, _, _ = check_safety([make_obj(1, "person", *IN_CRANE)], W, H, 0.0)
    flush_events(events)
    stored = db.get_recent_events()
    assert len(stored) == 1 and stored[0]["zone_id"] == "crane_swing" and stored[0]["severity"] == "HIGH"
