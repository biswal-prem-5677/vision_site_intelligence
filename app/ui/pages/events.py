"""The events page."""
from __future__ import annotations

from datetime import datetime

import streamlit as st

from app.database import get_recent_events
from app.services.event_log import CATEGORIES, SEVERITIES, events_to_csv, filter_events
from app.ui.components import page_title, render_event_row

MAX_EVENTS = 2000  # how far back the filters search


def render_events():
    page_title("Events", "Chronological Safety & Operational Activity Log")

    f1, f2, f3, f4 = st.columns(4)
    with f1:
        severity = st.selectbox("Severity", ["All", *SEVERITIES], index=0)
    with f2:
        category = st.selectbox("Event Category", ["All", *CATEGORIES], index=0)
    with f3:
        search = st.text_input("Search", placeholder="Filter by message or zone...")
    with f4:
        limit = st.slider("Records", 10, 100, 30, 10)

    matching = filter_events(get_recent_events(MAX_EVENTS), severity, category, search)
    shown = matching[:limit]

    with st.container(border=True):
        if shown:
            for evt in shown:
                render_event_row(evt)
        else:
            st.caption("No events match the current filters.")

    c1, c2 = st.columns([1, 3])
    with c1:
        st.download_button("Export CSV", data=events_to_csv(matching), file_name=f"site-events-{datetime.now():%Y%m%d-%H%M}.csv",
                           mime="text/csv", disabled=not matching)
    with c2:
        st.caption(f"{len(matching)} matching events (showing {len(shown)}). The export includes every match, not just the visible rows.")
