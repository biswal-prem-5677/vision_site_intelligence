"""The per-frame processing pipeline for the local camera path."""
from __future__ import annotations

import cv2
import numpy as np
import streamlit as st
import time
from app.config import PROCESS_FPS
from app.schemas import SiteMetrics
from app.services.activity_engine import get_asset_summary, get_display_label, is_person, update_activity
from app.services.risk_engine import calculate_safety_score, count_high_severity_entries
from app.services.safety_engine import check_safety, flush_events


def process_frame() -> bool:
    if not st.session_state.camera_running:
        return False

    if st.session_state.get("camera_source") == "Browser Camera (WebRTC)":
        return True

    cam = st.session_state.cam
    det = st.session_state.det
    trk = st.session_state.trk

    if cam is None or det is None or trk is None or not getattr(cam, "running", False):
        return False

    ret, frame = cam.read()
    if not ret or frame is None:
        return False

    now = time.time()

    if st.session_state.last_frame_time > 0:
        dt = now - st.session_state.last_frame_time
    else:
        dt = 1.0 / PROCESS_FPS
    st.session_state.last_frame_time = now
    raw_fps = 1.0 / dt if dt > 0 else 0.0
    st.session_state.fps = round(raw_fps, 1)

    elapsed = now - st.session_state._last_process_time
    min_interval = 1.0 / PROCESS_FPS
    if elapsed < min_interval:
        return True

    st.session_state._last_process_time = now
    h, w = frame.shape[:2]

    detections = det.detect(frame)
    tracked = trk.update(detections, w, h)
    update_activity(tracked, dt, w, h)

    active_violating_workers = 0
    active_zone_violations = 0
    if st.session_state.danger_zone_enabled:
        safety_events, active_violating_workers, active_zone_violations = check_safety(
            tracked, w, h, now, zones=st.session_state.safety_zones
        )
        if safety_events:
            flush_events(safety_events)
            st.session_state.session_events.extend(safety_events)
            if len(st.session_state.session_events) > 200:
                st.session_state.session_events = st.session_state.session_events[-200:]
    st.session_state.active_violations = active_violating_workers

    ann = frame.copy()

    # Draw Safety Zones
    if st.session_state.danger_zone_enabled and st.session_state.safety_zones:
        for zone in st.session_state.safety_zones:
            if not zone.get("enabled", True):
                continue
            pts = np.array(
                [[int(p[0] * w), int(p[1] * h)] for p in zone["polygon"]],
                dtype=np.int32,
            )
            bgr = zone.get("color_bgr", (0, 0, 255))
            overlay = ann.copy()
            cv2.fillPoly(overlay, [pts], (int(bgr[0] * 0.3), int(bgr[1] * 0.3), int(bgr[2] * 0.3)))
            cv2.addWeighted(overlay, 0.35, ann, 0.65, 0, ann)
            cv2.polylines(ann, [pts], isClosed=True, color=bgr, thickness=2)
            cv2.putText(
                ann, zone.get("name", "ZONE").upper(),
                (pts[0][0] + 5, max(pts[0][1] - 6, 15)),
                cv2.FONT_HERSHEY_SIMPLEX, 0.45, bgr, 2,
            )

    # Tracks
    for obj in tracked:
        color = (0, 0, 255) if obj.in_zone else (0, 255, 0)
        cv2.rectangle(
            ann,
            (int(obj.x1), int(obj.y1)),
            (int(obj.x2), int(obj.y2)),
            color, 2,
        )
        label = get_display_label(obj.class_name)
        label += f" #{obj.track_id:02d}"
        if obj.is_idle:
            label += " [IDLE]"
        cv2.putText(
            ann, label,
            (int(obj.x1), int(obj.y1) - 8),
            cv2.FONT_HERSHEY_SIMPLEX, 0.45, color, 2,
        )

    # Metrics
    asset_s = get_asset_summary(tracked)
    high_incidents = count_high_severity_entries(st.session_state.session_events)
    score, risk = calculate_safety_score(
        active_violations=active_violating_workers,
        session_incidents=high_incidents,
    )
    sum(1 for o in tracked if is_person(o.class_name))

    st.session_state.metrics = SiteMetrics(
        asset_count=asset_s["count"],
        avg_utilisation=asset_s["avg_util"],
        safety_score=score,
        risk_level=risk,
    )

    st.session_state.frame_buffer = ann
    return True
