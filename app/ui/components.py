"""Reusable Streamlit building blocks: cards, badges, tables and charts."""
from __future__ import annotations

import cv2
import streamlit as st
from app.services.activity_engine import get_display_label, is_equipment


def page_title(title: str, subtitle: str):
    st.markdown(f"""
    <div style="margin-bottom:12px;">
        <div style="font-size:1.3rem; font-weight:800; color:var(--text-primary); letter-spacing:0.04em;">{title}</div>
        <div style="font-size:0.75rem; color:var(--text-muted); text-transform:uppercase; letter-spacing:0.06em;">{subtitle}</div>
    </div>
    """, unsafe_allow_html=True)


def kpi_card(label: str, value: str, sub: str, color: str = "blue"):
    colors = {
        "blue": "#3b82f6", "green": "#10b981", "amber": "#f59e0b",
        "red": "#ef4444", "purple": "#8b5cf6", "gray": "#64748b",
    }
    accent = colors.get(color, "#3b82f6")
    st.markdown(f"""
    <div class="metric-card" style="border-top: 3px solid {accent};">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-sub">{sub}</div>
    </div>
    """, unsafe_allow_html=True)


def render_camera_feed():
    if st.session_state.get("camera_source") == "Browser Camera (WebRTC)":
        buf = st.session_state.frame_buffer
        if buf is not None:
            rgb = cv2.cvtColor(buf, cv2.COLOR_BGR2RGB)
            st.image(rgb, channels="RGB")
        else:
            st.info("📹 Camera initializing... Click **START** in persistent stream box above if camera permission is requested.")
    else:
        buf = st.session_state.frame_buffer
        if buf is not None:
            rgb = cv2.cvtColor(buf, cv2.COLOR_BGR2RGB)
            st.image(rgb, channels="RGB")
        else:
            offline_prompt()

    st.markdown(
        '<div style="font-size:0.7rem; color:var(--text-muted); margin-top:8px;">'
        '🔒 <strong>Camera Privacy Notice</strong>: Camera frames are processed in real-time '
        'for computer vision inference. Raw camera video is not recorded or stored by the application.'
        '</div>',
        unsafe_allow_html=True,
    )


def render_event_row(evt):
    sev = evt.get("severity", "LOW").lower()
    css_class = {"high": "high", "medium": "medium", "low": "low"}.get(sev, "low")
    ts = evt.get("timestamp", "")
    if ts and "T" in ts:
        ts = ts.split("T")[1][:8]
    elif ts:
        ts = str(ts)[:8]

    msg = evt.get("message", "—")
    tid = evt.get("track_id")
    if tid is not None:
        msg = f"#{tid:02d} — {msg}"

    st.markdown(f"""
    <div class="event-row event-row-{css_class}">
        <span style="font-size:0.75rem; color:var(--text-muted);">{ts}</span>
        <span style="float:right; font-size:0.7rem;">{sev_badge(sev)}</span>
        <div style="font-size:0.85rem; color:var(--text-primary); margin-top:2px;">{msg}</div>
    </div>
    """, unsafe_allow_html=True)


def sev_badge(sev: str) -> str:
    labels = {"high": "HIGH", "medium": "MEDIUM", "low": "LOW"}
    colors = {"high": "red", "medium": "amber", "low": "green"}
    c = colors.get(sev, "gray")
    return f'<span class="badge badge-{c}">{labels.get(sev, sev.upper())}</span>'


def status_badge(text: str) -> str:
    colors = {
        "Connected": "green", "Active": "green", "Configured": "green", "Online": "green",
        "Disconnected": "gray", "Not configured": "amber", "Not initialized": "gray",
        "Violation": "red",
    }
    c = colors.get(text, "blue")
    return f'<span class="badge badge-{c}">{text}</span>'


def render_safety_status():
    m = st.session_state.metrics
    st.metric("Score", f"{m.safety_score}/100", delta=m.risk_level)
    st.caption(f"Workers: {m.worker_count} | Violators: {st.session_state.active_violations}")


def asset_table(items):
    rows = []
    for item in items:
        rows.append({
            "Track ID": f"#{item['id']:02d}",
            "Detected Class": item["class"],
            "Status": item["status"],
            "Active Time": f"{item['active_s']:.1f}s",
            "Idle Time": f"{item['idle_s']:.1f}s",
            "Utilisation": f"{item['util']:.1f}%",
        })
    st.dataframe(rows, hide_index=True)


def tracked_from_session():
    trk = st.session_state.trk
    if trk is None:
        return []
    return list(trk.tracks.values())


def render_active_idle_chart(tracked):
    try:
        import importlib
        px = importlib.import_module("plotly.express")
        asset_items = [o for o in tracked if is_equipment(o.class_name)]
        if not asset_items:
            st.caption("No equipment tracked.")
            return
        labels = [f"{get_display_label(o.class_name)} #{o.track_id:02d}" for o in asset_items]
        active_vals = [o.active_time for o in asset_items]
        idle_vals = [o.idle_time for o in asset_items]
        fig = px.bar(
            x=labels,
            y=[active_vals, idle_vals],
            barmode="stack",
            labels={"x": "Asset", "y": "Seconds"},
            color_discrete_sequence=["#10b981", "#64748b"],
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#a0aec0",
            height=280,
            margin=dict(l=10, r=10, t=10, b=10),
            legend=dict(orientation="h", y=-0.15),
        )
        fig.update_xaxes(gridcolor="#253040")
        fig.update_yaxes(gridcolor="#253040")
        st.plotly_chart(fig)
    except Exception:
        st.caption("Install plotly for charts.")


def render_util_chart(tracked):
    try:
        import importlib
        px = importlib.import_module("plotly.express")
        asset_items = [o for o in tracked if is_equipment(o.class_name)]
        if not asset_items:
            st.caption("No equipment tracked.")
            return
        labels = [f"#{o.track_id:02d}" for o in asset_items]
        utils = []
        for o in asset_items:
            total = o.active_time + o.idle_time
            u = (o.active_time / total * 100) if total > 0 else 0.0
            utils.append(round(u, 1))

        fig = px.bar(
            x=labels,
            y=utils,
            labels={"x": "Asset", "y": "Utilisation %"},
            color=utils,
            color_continuous_scale=["#ef4444", "#f59e0b", "#10b981"],
            range_color=[0, 100],
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#a0aec0",
            height=280,
            margin=dict(l=10, r=10, t=10, b=10),
            showlegend=False,
        )
        fig.update_xaxes(gridcolor="#253040")
        fig.update_yaxes(gridcolor="#253040", range=[0, 100])
        st.plotly_chart(fig)
    except Exception:
        st.caption("Install plotly for charts.")


def render_event_chart(events):
    try:
        import importlib
        px = importlib.import_module("plotly.express")
        if not events:
            st.caption("No events to chart.")
            return
        counts = {"HIGH": 0, "MEDIUM": 0, "LOW": 0}
        for e in events:
            s = e.get("severity", "LOW").upper()
            counts[s] = counts.get(s, 0) + 1

        labels = list(counts.keys())
        values = list(counts.values())
        colors_map = {"HIGH": "#ef4444", "MEDIUM": "#f59e0b", "LOW": "#10b981"}

        fig = px.pie(
            names=labels,
            values=values,
            color=labels,
            color_discrete_map=colors_map,
            hole=0.55,
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            font_color="#a0aec0",
            height=260,
            margin=dict(l=10, r=10, t=10, b=10),
            showlegend=True,
            legend=dict(orientation="h", y=-0.1),
        )
        st.plotly_chart(fig)
    except ImportError:
        st.caption("Install plotly for charts.")


def offline_prompt():
    st.markdown("""
    <div style="text-align:center; padding: 30px;">
        <div style="font-size:2.5rem; margin-bottom:8px;">📹</div>
        <div style="font-size:1.0rem; font-weight:600; margin-bottom:4px;">Camera Offline</div>
        <div style="color:var(--text-muted); font-size:0.85rem;">
            Click <strong>Start Camera</strong> in the sidebar to begin live monitoring.
        </div>
    </div>
    """, unsafe_allow_html=True)
