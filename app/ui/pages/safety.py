"""The safety page."""
from __future__ import annotations

import streamlit as st
from app.ui.components import kpi_card, page_title


def render_safety():
    page_title("Safety", "Worker Safety Intelligence & Penalty Model")

    m = st.session_state.metrics
    av = st.session_state.active_violations

    risk_info = {
        "LOW": ("Low risk — normal site operations", "green"),
        "MODERATE": ("Moderate risk — active caution required", "amber"),
        "HIGH": ("High risk — immediate safety attention required", "red"),
    }
    risk_text, risk_color = risk_info.get(m.risk_level, ("Unknown", "gray"))

    with st.container(border=True):
        st.markdown(f'<div style="font-weight:700; font-size:0.9rem; color:var(--accent-{risk_color});">CURRENT SITE RISK LEVEL: {m.risk_level}</div>', unsafe_allow_html=True)
        st.write(risk_text)

    st.markdown("<br/>", unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi_card("Safety Score", str(m.safety_score), "0–100 score", "amber")
    with c2:
        kpi_card("Workers Detected", str(m.worker_count), "on site", "blue")
    with c3:
        zone_status = "VIOLATION" if av > 0 else "Clear"
        zone_color = "red" if av > 0 else "green"
        kpi_card("Zone Status", zone_status, "zone monitor", zone_color)
    with c4:
        kpi_card("Active Violators", str(av), "in zones", "red")

    st.markdown("<br/>", unsafe_allow_html=True)

    col_a, col_b = st.columns(2)
    with col_a:
        with st.container(border=True):
            st.caption("CONFIGURED SAFETY ZONES")
            for z in st.session_state.safety_zones:
                status_text = "ENABLED" if z.get("enabled", True) else "DISABLED"
                st.markdown(
                    f"<div style='margin-bottom:8px;'>{z['icon']} <strong>{z['name']}</strong> — "
                    f"<span style='color:{z['color_hex']}; font-weight:600;'>{z['severity']} RISK ({status_text})</span></div>",
                    unsafe_allow_html=True,
                )

    with col_b:
        with st.container(border=True):
            st.caption("SAFETY SCORING & PPE MODEL")
            st.write("• Base Score: **100**")
            st.write("• Safety Zone Entry Penalty: **-20**")
            st.write("• Repeated Zone Violation Penalty: **-5**")
            st.markdown("---")
            st.caption("PPE DETECTION MODEL STATUS")
            st.markdown('<span class="badge badge-amber">PPE DETECTION: Not configured</span>', unsafe_allow_html=True)
            st.caption("Standard YOLOv8n COCO model detects person bounding boxes. Construction PPE compliance requires custom fine-tuned model weights.")
