"""Smoke test: every page of the Streamlit app renders without raising an exception."""
import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest

from tests.conftest import ROOT

from app.ui.pages import PAGES as REGISTRY

PAGES = list(REGISTRY)


@pytest.mark.parametrize("page", PAGES)
def test_page_renders(page, monkeypatch):
    monkeypatch.chdir(ROOT)
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=90)
    at.session_state["page"] = page
    at.run()
    assert not at.exception, [e.value for e in at.exception]
