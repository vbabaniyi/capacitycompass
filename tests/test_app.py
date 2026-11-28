"""Headless app tests (st.testing AppTest): every page renders without exceptions; the region page reacts to input."""
import pytest
from streamlit.testing.v1 import AppTest

ENTRY = "../app/Home.py"
PAGES = ["app_pages/briefing.py", "app_pages/region.py", "app_pages/compare.py", "app_pages/impact.py",
         "app_pages/analyses.py", "app_pages/method.py"]


@pytest.fixture
def app():
    return AppTest.from_file(ENTRY, default_timeout=60).run()


def test_home_renders(app):
    assert not app.exception, app.exception
    assert any("What your region owns" in t.value for t in app.title)


@pytest.mark.parametrize("page", PAGES[1:])
def test_each_page_renders(app, page):
    app.switch_page(page).run()
    assert not app.exception, app.exception


def test_region_page_changes_with_selection(app):
    import pandas as pd
    from healthtrack.config import PROCESSED
    b = pd.read_parquet(PROCESSED / "region_board.parquet")
    app.switch_page("app_pages/region.py").run()
    assert app.title[0].value == "GBR-R07"
    sid = int(b.loc[b.system_code == "SWE-R06", "system_id"].iloc[0])
    app.selectbox(key="region").set_value(sid).run()
    assert not app.exception, app.exception
    assert app.title[0].value == "SWE-R06"
    # changing the occupancy assumption reruns the live estimate without error
    app.slider(key="occ").set_value(0.9).run()
    assert not app.exception, app.exception
    assert any(m.label == "Bed-days released a year" for m in app.metric)
    app.segmented_control(key="bench").set_value("Ambition: best regions (25th percentile)").run()
    assert not app.exception, app.exception
