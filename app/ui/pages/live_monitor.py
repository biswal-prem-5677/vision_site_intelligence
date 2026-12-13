"""The live monitor page."""
from __future__ import annotations

import streamlit as st
from app.ui.components import page_title, render_camera_feed, render_event_row


def render_live_monitor():
    page_title("Live Monitor", "Hero Canvas — Real-Time Computer Vision Stream")

    ctrl = st.columns(5)
    with ctrl[0]:
        cam_state = "LIVE" if st.session_state.camera_running else "OFFLINE"
        st.metric("Camera Stream", cam_state)
    with ctrl[1]:
        st.metric("Stream FPS", f"{st.session_state.fps:.1f}")
    with ctrl[2]:
        st.metric("Inference", f"{st.session_state.inference_fps:.1f} FPS")
    with ctrl[3]:
        st.metric("Active Violations", str(st.session_state.active_violations))
    with ctrl[4]:
        st.metric("Detection Model", "YOLOv8n")

    st.markdown("<br/>", unsafe_allow_html=True)

    cam_col, command_panel = st.columns([2.5, 1])
    with cam_col:
        with st.container(border=True):
            st.caption("LIVE VISION CANVAS")
            render_camera_feed()

    with command_panel:
        with st.container(border=True):
            st.caption("SITE COMMAND METRICS")
            m = st.session_state.metrics
            st.write(f"• Workers Detected: **{m.worker_count}**")
            st.write(f"• Equipment Tracked: **{m.asset_count}**")
            st.write(f"• Active Violations: **{st.session_state.active_violations}**")
            st.write(f"• Current Risk Level: **{m.risk_level}**")
            st.write(f"• Safety Score: **{m.safety_score}/100**")

        with st.container(border=True):
            st.caption("LIVE INCIDENTS STREAM")
            session_evts = st.session_state.session_events
            if session_evts:
                for evt in list(reversed(session_evts))[:8]:
                    if isinstance(evt, dict):
                        render_event_row(evt)
                    else:
                        render_event_row({
                            "timestamp": "Live",
                            "severity": getattr(evt, "severity", "LOW"),
                            "message": getattr(evt, "message", "Event"),
                            "track_id": getattr(evt, "track_id", None),
                        })
            else:
                st.caption("No active incidents in current session.")
