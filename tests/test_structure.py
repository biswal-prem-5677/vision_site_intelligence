"""Guards against the app drifting back into a monolith or growing dead entries."""
import inspect
import re

from tests.conftest import ROOT


def test_entry_point_stays_thin():
    assert len((ROOT / "app.py").read_text().splitlines()) < 70


def test_every_page_has_a_unique_label_and_a_renderer():
    from app.ui.pages import PAGES
    assert len(PAGES) == 9
    for label, (icon, render) in PAGES.items():
        assert icon and callable(render) and not inspect.signature(render).parameters, label


def test_sidebar_is_built_from_the_registry_not_a_hand_kept_list():
    shell = (ROOT / "app" / "ui" / "shell.py").read_text()
    assert "for label, (icon, _) in PAGES.items()" in shell
    assert not re.search(r'nav_page\("', shell)


def test_services_do_not_depend_on_the_ui():
    for path in (ROOT / "app" / "services").glob("*.py"):
        assert "streamlit" not in path.read_text().replace("streamlit-webrtc", "") or path.name == "webrtc_engine.py", path.name
        assert "app.ui" not in path.read_text(), path.name


def test_startup_work_runs_once_not_on_every_rerun():
    app = (ROOT / "app.py").read_text()
    assert "@st.cache_resource" in app and "init_db()" in app
    assert app.count("init_db()") == 1
