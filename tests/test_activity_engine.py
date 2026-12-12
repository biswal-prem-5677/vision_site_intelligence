import pytest

from app.config import IDLE_TIME_THRESHOLD, MOVEMENT_THRESHOLD
from app.services.activity_engine import get_asset_summary, get_display_label, update_activity
from tests.conftest import make_obj

W, H = 640, 480


def step(obj, dt=1.0, moving=False):
    obj.movement = MOVEMENT_THRESHOLD + 5 if moving else 0.0
    update_activity([obj], dt, W, H)


def test_moving_equipment_is_active(db):
    truck = make_obj(1, "truck")
    step(truck, 1.0, moving=True)
    assert truck.active_time == 1.0 and truck.idle_time == 0.0 and not truck.is_idle


def test_equipment_is_flagged_idle_after_the_threshold(db):
    truck = make_obj(1, "truck")
    for _ in range(int(IDLE_TIME_THRESHOLD) - 1):
        step(truck)
    assert not truck.is_idle
    step(truck)
    assert truck.is_idle


def test_movement_clears_the_idle_flag(db):
    truck = make_obj(1, "truck")
    for _ in range(int(IDLE_TIME_THRESHOLD) + 1):
        step(truck)
    assert truck.is_idle
    step(truck, moving=True)
    assert not truck.is_idle and truck.idle_streak == 0.0


def test_utilisation_keeps_its_idle_history(db):
    """Regression: idle time used to reset on movement, so 100 s idle + 1 s moving read as 100% utilised."""
    truck = make_obj(1, "truck")
    for _ in range(100):
        step(truck)
    step(truck, moving=True)
    summary = get_asset_summary([truck])
    assert truck.idle_time == pytest.approx(100.0)
    assert summary["items"][0]["util"] == pytest.approx(1 / 101 * 100, abs=0.1)


def test_people_are_not_treated_as_equipment(db):
    person = make_obj(1, "person")
    step(person, moving=True)
    assert person.active_time == 0 and get_asset_summary([person])["count"] == 0


def test_summary_counts_and_average(db):
    a, b = make_obj(1, "truck"), make_obj(2, "car", cx=300)
    for _ in range(4):
        step(a, moving=True)           # 100% utilised
        step(b)                        # 0% utilised
    s = get_asset_summary([a, b])
    assert (s["count"], s["active"], s["idle"]) == (2, 1, 1)
    assert s["avg_util"] == pytest.approx(50.0)


def test_metrics_are_persisted_per_track(db):
    truck = make_obj(7, "truck")
    step(truck, 2.0, moving=True)
    row = db.get_asset_metrics(7)
    assert row["active_seconds"] == 2.0 and row["utilisation_percent"] == 100.0


@pytest.mark.parametrize("name,label", [("car", "Vehicle"), ("PERSON", "Person"), ("crane", "Crane")])
def test_display_labels(name, label):
    assert get_display_label(name) == label
