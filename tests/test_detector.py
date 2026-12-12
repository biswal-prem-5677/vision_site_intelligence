from tests.conftest import FakeBox, FakeYOLO


def test_detections_are_parsed_with_class_names_and_boxes():
    from app.services.detector import Detector
    FakeYOLO.next_boxes = [FakeBox(0, 0.91, [10, 20, 50, 90]), FakeBox(2, 0.62, [100, 100, 220, 180])]
    dets = Detector(use_cpu=True).detect(frame=None)
    assert [d.class_name for d in dets] == ["person", "car"]
    assert dets[0].confidence == 0.91 and (dets[0].x1, dets[0].y1, dets[0].x2, dets[0].y2) == (10, 20, 50, 90)
    assert all(d.track_id is None for d in dets)


def test_empty_result_gives_an_empty_list():
    from app.services.detector import Detector
    FakeYOLO.next_boxes = []
    assert Detector(use_cpu=True).detect(frame=None) == []
