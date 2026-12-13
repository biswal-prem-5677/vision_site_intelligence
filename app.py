"""Site Intelligence: industrial vision monitoring dashboard (Streamlit entry point).

Run with ``streamlit run app.py``. Layout lives in ``app/ui``; detection, tracking, safety and
activity logic live in ``app/services`` and are independent of Streamlit.
"""
import time

import streamlit as st
from dotenv import load_dotenv

from app.database import init_db
from app.ui.pages import PAGES
from app.ui.pipeline import process_frame
from app.ui.shell import mount_webrtc, render_header, render_sidebar
from app.ui.state import init_session
from app.ui.theme import inject_theme

load_dotenv()


@st.cache_resource
def _bootstrap() -> bool:
    """One-time start-up work. Streamlit re-runs this script constantly, so this must not repeat."""
    init_db()
    return True


_bootstrap()

st.set_page_config(
    page_title="Site Intelligence | Industrial Command Center",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_session()
inject_theme()
render_header()
mount_webrtc()
render_sidebar()
process_frame()

_, render_page = PAGES.get(st.session_state.page, PAGES["Dashboard"])
render_page()

# The local-camera path polls: re-run shortly after each frame.
if st.session_state.camera_running and st.session_state.get("camera_source") == "Local Camera / Video File / Stream":
    time.sleep(0.08)
    st.rerun()
