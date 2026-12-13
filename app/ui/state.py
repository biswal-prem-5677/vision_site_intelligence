"""Session state and camera lifecycle."""
from __future__ import annotations

import copy
import os
import streamlit as st
from app.config import CONFIDENCE_THRESHOLD, SAFETY_ZONES
from app.database import clear_all_data
from app.schemas import SiteMetrics
from app.services.camera import Camera
from app.services.detector import Detector
from app.services.gemini_service import GeminiService
from app.services.tracker import SimpleTracker


def get_gemini_api_key() -> str:
    key = ""
    try:
        if hasattr(st, "secrets") and "GEMINI_API_KEY" in st.secrets:
            key = st.secrets["GEMINI_API_KEY"]
    except Exception:
        pass
    if not key:
        key = os.environ.get("GEMINI_API_KEY", "")
    if not key:
        for env_file in [".env", ".env.example"]:
            if os.path.exists(env_file):
                try:
                    with open(env_file, "r", encoding="utf-8") as f:
                        for line in f:
                            if line.strip().startswith("GEMINI_API_KEY"):
                                parts = line.strip().split("=", 1)
                                if len(parts) == 2:
                                    extracted = parts[1].strip("'\" \r\n")
                                    if extracted and "your_gemini" not in extracted.lower():
                                        key = extracted
                                        break
                except Exception:
                    pass
            if key:
                break
    return key


def start_camera():
    if st.session_state.camera_running:
        return
    try:
        if st.session_state.cam is None:
            st.session_state.cam = Camera()
        if st.session_state.det is None:
            st.session_state.det = Detector()
        if st.session_state.trk is None:
            st.session_state.trk = SimpleTracker()

        if st.session_state.gemini_svc is None:
            api_key = get_gemini_api_key()
            if api_key and "your_gemini" not in api_key.lower() and len(api_key) > 10:
                st.session_state.gemini_svc = GeminiService(api_key)

        if st.session_state.cam.start():
            st.session_state.camera_running = True
            st.session_state.session_events = []
            st.session_state.trk = SimpleTracker()
            st.session_state.last_frame_time = 0.0
            st.session_state._last_process_time = 0.0
            st.session_state.ai_summary = "Camera active — visit AI Reports for executive summary."
        else:
            st.error("Cannot open local camera source.")
    except Exception as e:
        st.error(f"Camera error: {e}")


def stop_camera():
    if st.session_state.cam:
        st.session_state.cam.stop()
    st.session_state.camera_running = False
    st.session_state.frame_buffer = None
    st.session_state.active_violations = 0


def clear_data():
    clear_all_data()
    st.session_state.session_events = []
    st.session_state.metrics = SiteMetrics()
    st.session_state.ai_summary = "Data cleared. Start camera to begin monitoring."
    st.session_state.trk = SimpleTracker()
    st.session_state.frame_buffer = None
    st.session_state.active_violations = 0
    st.session_state.fps = 0.0
    st.session_state.inference_fps = 0.0


def init_session():
    """Create every session-state key the app relies on (idempotent)."""
    defaults = {
        "camera_source": "Browser Camera (WebRTC)",
        "camera_running": False,
        "frame_buffer": None,
        "last_frame_time": 0.0,
        "session_events": [],
        "metrics": SiteMetrics(),
        "ai_summary": "Start camera to begin real-time site monitoring.",
        "fps": 0.0,
        "inference_fps": 0.0,
        "page": "Dashboard",
        "active_violations": 0,
        "confidence_threshold": CONFIDENCE_THRESHOLD,
        "idle_threshold": 3.0,
        "danger_zone_enabled": True,
        "safety_zones": copy.deepcopy(SAFETY_ZONES),
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

    if "cam" not in st.session_state:
        st.session_state.cam = None
    if "det" not in st.session_state:
        st.session_state.det = None
    if "trk" not in st.session_state:
        st.session_state.trk = None
    if "gemini_svc" not in st.session_state:
        st.session_state.gemini_svc = None
    if "_last_process_time" not in st.session_state:
        st.session_state._last_process_time = 0.0
