"""The ai reports page."""
from __future__ import annotations

import streamlit as st
from app.database import get_recent_events
from app.services.gemini_service import GeminiService
from app.ui.components import page_title
from app.ui.state import get_gemini_api_key


def render_ai_reports():
    page_title("AI Reports", "Executive Site Intelligence & Automated Summaries")

    if st.button("🤖 Generate AI Executive Report", type="primary"):
        generate_report()

    st.markdown("<br/>", unsafe_allow_html=True)
    with st.container(border=True):
        st.caption("LATEST EXECUTIVE REPORT")
        st.write(st.session_state.ai_summary)


def generate_report():
    with st.spinner("Analyzing site telematics and safety logs with Gemini..."):
        try:
            svc = st.session_state.gemini_svc
            if svc is None:
                api_key = get_gemini_api_key()
                if api_key and len(api_key) > 10:
                    svc = GeminiService(api_key)
                    st.session_state.gemini_svc = svc

            m = st.session_state.metrics
            data = {
                "workers": m.worker_count,
                "active_violations": st.session_state.active_violations,
                "safety_events": len(get_recent_events(100)) + len(st.session_state.session_events),
                "asset_utilisation": m.avg_utilisation,
                "risk": m.risk_level,
                "safety_score": m.safety_score,
            }

            if svc:
                st.session_state.ai_summary = svc.generate_summary(data)
                src = getattr(svc, "last_generation_source", "gemini")
                if src == "gemini":
                    st.success("Executive report generated via Gemini 2.0 Flash AI.")
                else:
                    st.info("Executive report generated via Deterministic Fallback Engine (Gemini API offline/unconfigured).")
            else:
                st.session_state.ai_summary = manual_fallback(data)
                st.info("Executive report generated via Deterministic Fallback Engine.")
        except Exception as e:
            st.error(f"Report generation error: {e}")


def manual_fallback(data: dict) -> str:
    parts = []
    if data["active_violations"] > 0:
        parts.append(f"CRITICAL: {data['active_violations']} worker(s) currently detected inside active Safety Zones. Immediate site supervisor attention required.")
    else:
        parts.append("Site safety conditions are currently clear with zero active zone violations.")

    parts.append(f"Equipment utilisation is recorded at {data['asset_utilisation']:.1f}%.")
    parts.append(f"Overall site safety score is {data['safety_score']}/100 ({data['risk']} risk).")
    parts.append("Recommended supervisor action: Enforce safety zone perimeter boundaries and monitor stationary equipment.")
    return " ".join(parts)
