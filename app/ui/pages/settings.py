"""The settings page."""
from __future__ import annotations

import os
import streamlit as st
from app.ui.components import page_title, status_badge
from app.ui.state import get_gemini_api_key


def render_settings():
    page_title("Settings", "System Configuration & Diagnostic Telemetry")

    col_a, col_b = st.columns(2)
    with col_a:
        with st.container(border=True):
            st.caption("DETECTION ENGINE TUNING")
            new_conf = st.slider("YOLO Confidence Threshold", 0.1, 0.9, float(st.session_state.confidence_threshold), 0.05)
            new_idle = st.slider("Asset Idle Threshold (seconds)", 1.0, 10.0, float(st.session_state.idle_threshold), 0.5)
            st.session_state.confidence_threshold = new_conf
            st.session_state.idle_threshold = new_idle

    with col_b:
        with st.container(border=True):
            st.caption("SYSTEM DIAGNOSTICS")

            cam_status = "Connected" if st.session_state.camera_running else "Disconnected"
            st.markdown(f"Camera Stream: {status_badge(cam_status)}", unsafe_allow_html=True)
            st.markdown(f"YOLO Model: {status_badge('YOLOv8n')}", unsafe_allow_html=True)

            api_key = get_gemini_api_key()
            gemini_on = bool(api_key and len(api_key) > 10 and "your_gemini" not in api_key.lower())
            gemini_status = "Configured" if gemini_on else "Not configured"
            st.markdown(f"Gemini AI: {status_badge(gemini_status)}", unsafe_allow_html=True)

            db_exists = os.path.exists("data/site.db")
            db_status = "Active" if db_exists else "Not initialized"
            st.markdown(f"SQLite DB: {status_badge(db_status)}", unsafe_allow_html=True)
