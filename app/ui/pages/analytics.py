"""The analytics page."""
from __future__ import annotations

import streamlit as st
from app.database import get_recent_events
from app.ui.components import kpi_card, page_title, render_active_idle_chart, render_event_chart, render_util_chart, tracked_from_session


def render_analytics():
    page_title("Analytics", "Operational Intelligence & Metrics Trends")

    m = st.session_state.metrics
    session_events = st.session_state.session_events
    high_risk_session = sum(
        1 for e in session_events
        if (isinstance(e, dict) and e.get("severity") == "HIGH") or (hasattr(e, "severity") and e.severity == "HIGH")
    )

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi_card("Avg Utilisation", f"{m.avg_utilisation:.1f}%", "active session", "green")
    with c2:
        kpi_card("Session Events", str(len(session_events)), "active session", "blue")
    with c3:
        kpi_card("High-Risk Events", str(high_risk_session), "active session", "red")
    with c4:
        kpi_card("Workers Detected", str(m.worker_count), "active session", "purple")

    st.markdown("<br/>", unsafe_allow_html=True)

    tracked = tracked_from_session()
    col_a, col_b = st.columns(2)
    with col_a:
        with st.container(border=True):
            st.caption("ACTIVE vs IDLE TIME (SESSION)")
            render_active_idle_chart(tracked)

    with col_b:
        with st.container(border=True):
            st.caption("UTILISATION BY ASSET")
            render_util_chart(tracked)

    st.markdown("<br/>", unsafe_allow_html=True)
    with st.container(border=True):
        st.caption("EVENT SEVERITY DISTRIBUTION (SESSION)")
        event_dicts = []
        for e in session_events:
            if isinstance(e, dict):
                event_dicts.append(e)
            elif hasattr(e, "severity"):
                event_dicts.append({"severity": e.severity})
        render_event_chart(event_dicts)

    st.markdown("<br/>", unsafe_allow_html=True)
    with st.container(border=True):
        st.caption("PERSISTED HISTORICAL ANALYTICS (DATABASE)")
        db_events = get_recent_events(100)
        st.write(f"• Total Historical Database Events Logged: **{len(db_events)}**")
        st.write(f"• High-Risk Historical Events: **{sum(1 for e in db_events if e.get('severity') == 'HIGH')}**")
