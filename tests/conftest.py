"""Test setup: isolated database and a stand-in for ultralytics, so no GPU stack is needed."""
import os
import sys
import tempfile
import types
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# Must be set before any `app.*` import: the database module creates the folder on import.
_TMP = tempfile.mkdtemp(prefix="vsi_tests_")
os.environ["SITE_DB_PATH"] = str(Path(_TMP) / "site.db")


class _Tensor:
    def __init__(self, values):
        self._v = np.asarray(values, dtype=float)

    def __getitem__(self, i):
        return _Tensor(self._v[i]) if self._v.ndim else self._v

    def __float__(self):
        return float(self._v)

    def __int__(self):
        return int(self._v)

    def cpu(self):
        return self

    def numpy(self):
        return self._v


class FakeBox:
    def __init__(self, cls_id, conf, xyxy):
        self.cls, self.conf, self.xyxy = _Tensor([cls_id]), _Tensor([conf]), _Tensor([xyxy])


class FakeYOLO:
    """Mimics the parts of ultralytics.YOLO that Detector uses."""
    names = {0: "person", 1: "bicycle", 2: "car", 7: "truck"}
    next_boxes = []

    def __init__(self, *_args, **_kwargs):
        pass

    def to(self, _device):
        return self

    def __call__(self, _frame, **_kwargs):
        return [types.SimpleNamespace(boxes=list(FakeYOLO.next_boxes))]


_fake = types.ModuleType("ultralytics")
_fake.YOLO = FakeYOLO
sys.modules["ultralytics"] = _fake


@pytest.fixture()
def db():
    from app import database
    database.init_db()
    database.clear_all_data()
    yield database
    database.clear_all_data()


def make_obj(track_id=1, cls="person", cx=100.0, cy=100.0, **kw):
    from app.schemas import TrackedObject
    return TrackedObject(track_id=track_id, class_name=cls, confidence=0.9,
                         x1=cx - 20, y1=cy - 20, x2=cx + 20, y2=cy + 20, cx=cx, cy=cy, **kw)


def make_det(cls="person", x1=0, y1=0, x2=40, y2=40, conf=0.9):
    from app.schemas import Detection
    return Detection(track_id=None, class_name=cls, confidence=conf, x1=x1, y1=y1, x2=x2, y2=y2)
