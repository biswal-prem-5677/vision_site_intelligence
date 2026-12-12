"""IoU-based multi-object tracker.

Detections are matched to existing tracks by Intersection-over-Union. Three rules keep the
output trustworthy:

  * A detection can only continue a track of the **same class** (a person box never becomes a car).
  * Matching is globally greedy by IoU, so the best overlaps win rather than whichever track is
    visited first.
  * A track is reported only after ``TRACKER_INIT_HIT_STREAK`` consecutive matches, and only on
    frames where it was actually seen. Tracks that are briefly lost keep their ID for
    ``TRACKER_MAX_AGE`` frames but are not reported as ghosts.
"""
from typing import List

import numpy as np

from app.config import TRACKER_INIT_HIT_STREAK, TRACKER_IOU_MATCH, TRACKER_MAX_AGE
from app.schemas import Detection, TrackedObject


class SimpleTracker:
    """Lightweight tracker: IoU matching with centroid-based movement estimates."""

    def __init__(self):
        self.next_id = 1
        self.tracks: dict[int, TrackedObject] = {}
        self.age: dict[int, int] = {}          # frames since last seen
        self.hit_streak: dict[int, int] = {}   # consecutive matched frames
        self.confirmed: set[int] = set()

    # -- geometry helpers -------------------------------------------------
    def _box_area(self, x1, y1, x2, y2):
        return max(0, x2 - x1) * max(0, y2 - y1)

    def _iou(self, a, b) -> float:
        x1 = max(a[0], b[0])
        y1 = max(a[1], b[1])
        x2 = min(a[2], b[2])
        y2 = min(a[3], b[3])
        inter = self._box_area(x1, y1, x2, y2)
        if inter == 0:
            return 0.0
        union = self._box_area(*a) + self._box_area(*b) - inter
        return inter / union if union > 0 else 0.0

    def _centroid(self, x1, y1, x2, y2):
        return ((x1 + x2) / 2, (y1 + y2) / 2)

    # -- main entry point -------------------------------------------------
    def update(self, detections: List[Detection], frame_width: int, frame_height: int) -> List[TrackedObject]:
        # 1. Candidate pairs: same class and enough overlap
        pairs = []
        for tid, trk in self.tracks.items():
            tb = (trk.x1, trk.y1, trk.x2, trk.y2)
            for di, d in enumerate(detections):
                if d.class_name != trk.class_name:
                    continue
                iou = self._iou(tb, (d.x1, d.y1, d.x2, d.y2))
                if iou >= TRACKER_IOU_MATCH:
                    pairs.append((iou, tid, di))

        # 2. Greedy global assignment, best overlap first
        pairs.sort(reverse=True)
        matched_tracks: set[int] = set()
        used_dets: set[int] = set()
        for _, tid, di in pairs:
            if tid in matched_tracks or di in used_dets:
                continue
            d = detections[di]
            trk = self.tracks[tid]
            cx, cy = self._centroid(d.x1, d.y1, d.x2, d.y2)
            trk.prev_cx, trk.prev_cy = trk.cx, trk.cy
            trk.movement = float(np.hypot(cx - trk.cx, cy - trk.cy))
            trk.x1, trk.y1, trk.x2, trk.y2 = d.x1, d.y1, d.x2, d.y2
            trk.confidence = d.confidence
            trk.cx, trk.cy = cx, cy
            self.age[tid] = 0
            self.hit_streak[tid] = self.hit_streak.get(tid, 0) + 1
            if self.hit_streak[tid] >= TRACKER_INIT_HIT_STREAK:
                self.confirmed.add(tid)
            matched_tracks.add(tid)
            used_dets.add(di)

        # 3. Unmatched tracks: tentative ones are dropped, confirmed ones may coast briefly
        for tid in list(self.tracks):
            if tid in matched_tracks:
                continue
            if tid not in self.confirmed:
                self._drop(tid)
                continue
            self.age[tid] = self.age.get(tid, 0) + 1
            if self.age[tid] > TRACKER_MAX_AGE:
                self._drop(tid)

        # 4. Start new (tentative) tracks for unmatched detections
        for di, d in enumerate(detections):
            if di in used_dets:
                continue
            cx, cy = self._centroid(d.x1, d.y1, d.x2, d.y2)
            tid = self.next_id
            self.next_id += 1
            self.tracks[tid] = TrackedObject(
                track_id=tid, class_name=d.class_name, confidence=d.confidence,
                x1=d.x1, y1=d.y1, x2=d.x2, y2=d.y2, cx=cx, cy=cy, prev_cx=cx, prev_cy=cy, movement=0.0,
            )
            self.age[tid] = 0
            self.hit_streak[tid] = 1
            if TRACKER_INIT_HIT_STREAK <= 1:
                self.confirmed.add(tid)

        # 5. Report confirmed tracks that were seen on this frame
        return [self.tracks[tid] for tid in self.tracks if tid in self.confirmed and self.age.get(tid, 0) == 0]

    def _drop(self, tid: int) -> None:
        self.tracks.pop(tid, None)
        self.age.pop(tid, None)
        self.hit_streak.pop(tid, None)
        self.confirmed.discard(tid)
