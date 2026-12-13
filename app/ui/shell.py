"""Persistent shell: header, WebRTC mount and sidebar."""
from __future__ import annotations

import streamlit as st
import time
from app.ui.pages import PAGES
from app.ui.state import clear_data, start_camera, stop_camera


def render_header() -> None:
    """Persistent top command header."""
    sys_status_class = "pill-green" if st.session_state.camera_running else "pill-gray"
    sys_status_text = "● SYSTEM LIVE" if st.session_state.camera_running else "○ SYSTEM READY"
    cam_status_text = f"CAMERA: {st.session_state.camera_source.split()[0]}"

    st.markdown(f"""
    <div class="command-header">
        <div>
            <div class="command-title">🏗️ SITE INTELLIGENCE COMMAND CENTER</div>
            <div class="command-subtitle">Real-Time Computer Vision • Multi-Zone Safety Engine • Operational Analytics</div>
        </div>
        <div class="status-badge-container">
            <span class="status-pill {sys_status_class}">{sys_status_text}</span>
            <span class="status-pill pill-blue">AI READY</span>
            <span class="status-pill pill-gray">{cam_status_text}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)


def mount_webrtc() -> None:
    """Mount the single persistent WebRTC stream and mirror its metrics into session state."""
    if st.session_state.get("camera_source") == "Browser Camera (WebRTC)":
        try:
            from streamlit_webrtc import webrtc_streamer, WebRtcMode
            from app.services.webrtc_engine import WebRTCVideoProcessor, RTC_CONFIGURATION

            with st.container(border=True):
                st.caption("PERSISTENT WEBRTC LIVE CAMERA STREAM (HD 720p)")
                webrtc_ctx = webrtc_streamer(
                    key="global_webrtc_streamer",
                    mode=WebRtcMode.SENDRECV,
                    rtc_configuration=RTC_CONFIGURATION,
                    video_processor_factory=WebRTCVideoProcessor,
                    media_stream_constraints={
                        "video": {
                            "width": {"ideal": 640, "max": 1280},
                            "height": {"ideal": 480, "max": 720},
                            "frameRate": {"ideal": 24, "max": 30},
                        },
                        "audio": False,
                    },
                    async_processing=True,
                )

            if webrtc_ctx and webrtc_ctx.state.playing and webrtc_ctx.video_processor:
                proc = webrtc_ctx.video_processor
                proc.danger_zone_enabled = st.session_state.danger_zone_enabled
                proc.zones = list(st.session_state.safety_zones)
                with proc.lock:
                    st.session_state.camera_running = True
                    st.session_state.metrics = proc.metrics
                    st.session_state.active_violations = proc.active_violations
                    st.session_state.fps = proc.fps
                    st.session_state.inference_fps = proc.inference_fps
                    if proc.session_events:
                        st.session_state.session_events = list(proc.session_events)
            else:
                if st.session_state.camera_source == "Browser Camera (WebRTC)":
                    st.session_state.camera_running = False
        except Exception as e:
            st.error(f"WebRTC Engine Initialization: {e}")


def nav_page(label: str, icon: str) -> bool:
    active = st.session_state.page == label
    if st.button(f"{icon} {label}", key=f"nav_{label}"):
        st.session_state.page = label
        st.rerun()
    return active


def render_sidebar() -> None:
    """Navigation and the camera control centre."""
    with st.sidebar:
        st.markdown(
            '<div class="panel-title" style="padding:4px 0 8px;">NAVIGATION</div>',
            unsafe_allow_html=True,
        )
        for label, (icon, _) in PAGES.items():
            nav_page(label, icon)

        st.markdown("---")

        # Global Camera Control Center
        with st.container(border=True):
            st.markdown('<div class="panel-title">GLOBAL CAMERA CONTROL</div>', unsafe_allow_html=True)

            st.session_state.camera_source = st.selectbox(
                "Source",
                ["Browser Camera (WebRTC)", "Local Camera / Video File / Stream"],
                index=0 if st.session_state.camera_source == "Browser Camera (WebRTC)" else 1,
                label_visibility="collapsed",
            )

            if st.session_state.camera_running:
                st.markdown('<span style="color:#10b981; font-size:0.8rem; font-weight:700;">● CAMERA STREAM ACTIVE</span>', unsafe_allow_html=True)
                st.caption(f"Source: {st.session_state.camera_source.split()[0]} | AI: {st.session_state.fps:.1f} FPS")
                if st.session_state.camera_source == "Local Camera / Video File / Stream":
                    if st.button("⏹ Stop Camera", key="btn_global_stop"):
                        stop_camera()
                        st.rerun()
            else:
                st.markdown('<span style="color:#64748b; font-size:0.8rem; font-weight:700;">○ CAMERA OFFLINE</span>', unsafe_allow_html=True)
                if st.session_state.camera_source == "Local Camera / Video File / Stream":
                    if st.button("▶ Start Camera", key="btn_global_start", type="primary"):
                        start_camera()
                        st.rerun()
                else:
                    st.caption("Click START in persistent WebRTC stream box above to grant camera access.")

            st.caption("Master Zone Monitoring")
            st.session_state.danger_zone_enabled = st.checkbox(
                "Enable Zone Engine",
                value=st.session_state.danger_zone_enabled,
            )

        st.markdown("---")
        st.caption("Data Reset")
        confirm_clear = st.checkbox("Confirm data reset", value=False, key="chk_confirm_reset")
        if st.button("Clear All Data", disabled=not confirm_clear):
            clear_data()
            st.success("All database and session data cleared!")
            time.sleep(0.3)
            st.rerun()
