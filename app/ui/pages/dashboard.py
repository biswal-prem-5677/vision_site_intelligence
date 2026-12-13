"""The dashboard page."""
from __future__ import annotations

import streamlit as st
from app.database import get_recent_events
from app.services.activity_engine import get_asset_summary
from app.ui.components import asset_table, kpi_card, page_title, render_camera_feed, render_event_row, render_safety_status, tracked_from_session


def render_dashboard():
    page_title("Dashboard", "Industrial operational overview & live conditions")

    m = st.session_state.metrics
    av = st.session_state.active_violations

    # KPI Cards
    _kpis = st.columns(5)
    with _kpis[0]:
        kpi_card("Workers Detected", str(m.worker_count), "on site", "blue")
    with _kpis[1]:
        kpi_card("Assets Tracked", str(m.asset_count), "equipment items", "purple")
    with _kpis[2]:
        kpi_card("Avg Utilisation", f"{m.avg_utilisation:.1f}%", "active equipment", "green")
    with _kpis[3]:
        kpi_card("Safety Score", str(m.safety_score), "out of 100", "amber")
    with _kpis[4]:
        risk_color = {"LOW": "green", "MODERATE": "amber", "HIGH": "red"}.get(m.risk_level, "gray")
        kpi_card("Site Risk", m.risk_level, f"{av} active violations", risk_color)

    st.markdown("<br/>", unsafe_allow_html=True)

    cam_col, right = st.columns([2, 1])
    with cam_col:
        with st.container(border=True):
            st.caption("LIVE COMMAND SNAPSHOT")
            render_camera_feed()

    with right:
        with st.container(border=True):
            st.caption("RECENT SAFETY INCIDENTS")
            events = get_recent_events(6)
            if events:
                for evt in events:
                    render_event_row(evt)
            else:
                st.caption("No safety incidents recorded.")

        with st.container(border=True):
            st.caption("ACTIVE SAFETY CONDITIONS")
            render_safety_status()

    st.markdown("<br/>", unsafe_allow_html=True)
    with st.container(border=True):
        st.caption("OPERATIONAL ASSET SUMMARY")
        tracked = tracked_from_session()
        if tracked:
            asset_sum = get_asset_summary(tracked)
            if asset_sum["items"]:
                asset_table(asset_sum["items"])
            else:
                st.caption("No equipment currently detected on camera field of view.")
        else:
            st.caption("Start camera to track operational assets.")

    st.markdown("<br/>", unsafe_allow_html=True)
    with st.container(border=True):
        st.caption("AI EXECUTIVE SUMMARY")
        st.write(st.session_state.ai_summary)
