import pytest

from app.config import TRACKER_INIT_HIT_STREAK, TRACKER_MAX_AGE
from app.services.tracker import SimpleTracker
from tests.conftest import make_det

W, H = 640, 480


def feed(trk, dets, n=1):
    out = None
    for _ in range(n):
        out = trk.update(dets, W, H)
    return out


def test_iou_known_values():
    t = SimpleTracker()
    assert t._iou((0, 0, 10, 10), (0, 0, 10, 10)) == 1.0
    assert t._iou((0, 0, 10, 10), (20, 20, 30, 30)) == 0.0
    assert t._iou((0, 0, 10, 10), (5, 0, 15, 10)) == pytest.approx(1 / 3)


def test_object_is_reported_only_after_the_confirmation_streak():
    trk = SimpleTracker()
    for frame in range(1, TRACKER_INIT_HIT_STREAK):
        assert trk.update([make_det()], W, H) == [], f"reported too early on frame {frame}"
    out = trk.update([make_det()], W, H)
    assert len(out) == 1 and out[0].track_id == 1


def test_identity_and_movement_follow_a_moving_object():
    trk = SimpleTracker()
    out = []
    for step in range(6):
        out = trk.update([make_det(x1=step * 5, x2=40 + step * 5)], W, H)
    assert [o.track_id for o in out] == [1]
    assert out[0].movement == pytest.approx(5.0)


def test_a_person_track_is_never_handed_to_a_car():
    trk = SimpleTracker()
    feed(trk, [make_det("person")], TRACKER_INIT_HIT_STREAK)
    out = feed(trk, [make_det("car")], TRACKER_INIT_HIT_STREAK)
    assert [o.class_name for o in out] == ["car"]
    assert out[0].track_id != 1


def test_no_ghost_objects_when_a_confirmed_track_is_briefly_lost():
    trk = SimpleTracker()
    feed(trk, [make_det()], TRACKER_INIT_HIT_STREAK)
    assert trk.update([], W, H) == []
    out = trk.update([make_det()], W, H)
    assert [o.track_id for o in out] == [1], "same object keeps its ID after a short gap"


def test_track_is_forgotten_after_max_age():
    trk = SimpleTracker()
    feed(trk, [make_det()], TRACKER_INIT_HIT_STREAK)
    feed(trk, [], TRACKER_MAX_AGE + 2)
    assert trk.tracks == {}
    out = feed(trk, [make_det()], TRACKER_INIT_HIT_STREAK)
    assert out[0].track_id == 2


def test_one_frame_false_positive_never_reaches_the_output():
    trk = SimpleTracker()
    assert trk.update([make_det()], W, H) == []
    assert trk.update([], W, H) == []
    assert trk.tracks == {}


def test_matching_is_by_best_overlap_not_list_order():
    trk = SimpleTracker()
    left, right = (0, 0, 40, 40), (60, 0, 100, 40)
    feed(trk, [make_det(x1=left[0], x2=left[2]), make_det(x1=right[0], x2=right[2])], TRACKER_INIT_HIT_STREAK)
    ids = {round(t.cx): t.track_id for t in trk.tracks.values()}
    moved_right_first = [make_det(x1=62, x2=102), make_det(x1=2, x2=42)]      # reversed order, small shift
    out = trk.update(moved_right_first, W, H)
    after = {round(t.cx): t.track_id for t in out}
    assert after[22] == ids[20] and after[82] == ids[80]


def test_ids_are_never_reused():
    trk = SimpleTracker()
    seen = set()
    for i in range(5):
        out = feed(trk, [make_det(x1=i * 200 % 600, x2=i * 200 % 600 + 40)], TRACKER_INIT_HIT_STREAK)
        seen |= {o.track_id for o in out}
        feed(trk, [], TRACKER_MAX_AGE + 2)
    assert len(seen) == 5
