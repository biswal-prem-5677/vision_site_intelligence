"""The safety zones page."""
from __future__ import annotations

import cv2
import numpy as np
import streamlit as st
from app.ui.components import page_title


def render_safety_zones():
    page_title("Safety Zones", "Multi-Zone Safety Management & 4-Point Polygon Editor")

    zones = st.session_state.safety_zones

    with st.container(border=True):
        st.caption("ACTIVE SAFETY ZONES OVERVIEW")
        z_cols = st.columns(len(zones) if zones else 1)
        for idx, z in enumerate(zones):
            with z_cols[idx % len(z_cols)]:
                status = "ACTIVE" if z.get("enabled", True) else "INACTIVE"
                color_hex = z.get("color_hex", "#3b82f6")
                st.markdown(f"""
                <div style="background:var(--bg-secondary); border:1px solid var(--border); border-left:4px solid {color_hex}; border-radius:4px; padding:10px;">
                    <div style="font-weight:700; font-size:0.85rem;">{z.get('icon','📍')} {z['name']}</div>
                    <div style="font-size:0.7rem; color:var(--text-muted); margin-top:2px;">Severity: <strong>{z['severity']}</strong> | Status: <strong>{status}</strong></div>
                </div>
                """, unsafe_allow_html=True)

    st.markdown("<br/>", unsafe_allow_html=True)

    col_editor, col_preview = st.columns([1.2, 1.8])

    with col_editor:
        with st.container(border=True):
            st.caption("4-POINT SAFETY ZONE POLYGON EDITOR (NORMALIZED COORDINATES)")

            zone_names = [z["name"] for z in zones]
            selected_name = st.selectbox("Select Zone to Edit", zone_names, index=0 if zone_names else 0)

            # Find target zone
            target_zone = next((z for z in zones if z["name"] == selected_name), zones[0] if zones else None)

            if target_zone:
                z_enabled = st.checkbox("Enable Zone Monitoring", value=target_zone.get("enabled", True), key=f"chk_en_{target_zone['id']}")
                target_zone["enabled"] = z_enabled

                st.caption("Normalized Polygon Vertices (0.00 – 1.00):")
                poly = target_zone.get("polygon", [(0.1, 0.1), (0.5, 0.1), (0.5, 0.5), (0.1, 0.5)])

                # Edit 4 vertices
                v1_x = st.slider("Vertex 1 X", 0.0, 1.0, float(poly[0][0]), 0.02, key=f"v1x_{target_zone['id']}")
                v1_y = st.slider("Vertex 1 Y", 0.0, 1.0, float(poly[0][1]), 0.02, key=f"v1y_{target_zone['id']}")

                v2_x = st.slider("Vertex 2 X", 0.0, 1.0, float(poly[1][0]), 0.02, key=f"v2x_{target_zone['id']}")
                v2_y = st.slider("Vertex 2 Y", 0.0, 1.0, float(poly[1][1]), 0.02, key=f"v2y_{target_zone['id']}")

                v3_x = st.slider("Vertex 3 X", 0.0, 1.0, float(poly[2][0]), 0.02, key=f"v3x_{target_zone['id']}")
                v3_y = st.slider("Vertex 3 Y", 0.0, 1.0, float(poly[2][1]), 0.02, key=f"v3y_{target_zone['id']}")

                v4_x = st.slider("Vertex 4 X", 0.0, 1.0, float(poly[3][0]), 0.02, key=f"v4x_{target_zone['id']}")
                v4_y = st.slider("Vertex 4 Y", 0.0, 1.0, float(poly[3][1]), 0.02, key=f"v4y_{target_zone['id']}")

                target_zone["polygon"] = [(v1_x, v1_y), (v2_x, v2_y), (v3_x, v3_y), (v4_x, v4_y)]

                st.success(f"Updated polygon boundaries for {target_zone['name']}")

    with col_preview:
        with st.container(border=True):
            st.caption("LIVE ZONE BOUNDARY PREVIEW CANVAS")
            buf = st.session_state.frame_buffer
            if buf is not None:
                preview_img = buf.copy()
            else:
                preview_img = np.zeros((720, 1280, 3), dtype=np.uint8) + 20

            # Draw all safety zones on preview
            h, w = preview_img.shape[:2]
            for z in zones:
                if not z.get("enabled", True):
                    continue
                pts = np.array([[int(p[0] * w), int(p[1] * h)] for p in z["polygon"]], dtype=np.int32)
                bgr = z.get("color_bgr", (0, 0, 255))
                overlay = preview_img.copy()
                cv2.fillPoly(overlay, [pts], (int(bgr[0] * 0.3), int(bgr[1] * 0.3), int(bgr[2] * 0.3)))
                cv2.addWeighted(overlay, 0.4, preview_img, 0.6, 0, preview_img)
                thickness = 4 if target_zone and z["id"] == target_zone["id"] else 2
                cv2.polylines(preview_img, [pts], isClosed=True, color=bgr, thickness=thickness)
                cv2.putText(
                    preview_img, z["name"].upper(),
                    (pts[0][0] + 5, max(pts[0][1] - 8, 15)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, bgr, 2,
                )

            rgb_preview = cv2.cvtColor(preview_img, cv2.COLOR_BGR2RGB)
            st.image(rgb_preview, use_container_width=True, channels="RGB")
            st.caption("The exact normalized polygon coordinates shown above are evaluated by the Safety Engine in real time.")
