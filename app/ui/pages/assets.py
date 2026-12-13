"""The assets page."""
from __future__ import annotations

import streamlit as st
from app.services.activity_engine import get_asset_summary
from app.ui.components import asset_table, kpi_card, page_title, tracked_from_session


def render_assets():
    page_title("Assets", "Equipment Utilisation & Motion Tracking")

    tracked = tracked_from_session()
    asset_s = get_asset_summary(tracked)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi_card("Tracked Equipment", str(asset_s["count"]), "items", "purple")
    with c2:
        kpi_card("Active Equipment", str(asset_s["active"]), "in motion", "green")
    with c3:
        kpi_card("Idle Equipment", str(asset_s["idle"]), "stationary", "amber")
    with c4:
        kpi_card("Avg Utilisation", f"{asset_s['avg_util']:.1f}%", "overall site", "blue")

    st.markdown("<br/>", unsafe_allow_html=True)
    with st.container(border=True):
        st.caption("DETECTED ASSETS (COCO PROXY CLASSES)")
        if asset_s["items"]:
            asset_table(asset_s["items"])
        else:
            st.caption("No equipment currently detected. Move vehicles or equipment proxies in front of camera.")
