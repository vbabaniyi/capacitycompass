"""CapacityCompass board app (Health Track): entry point. Run from the repo root: streamlit run app/Home.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT / "src", ROOT / "app"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import streamlit as st  # noqa: E402

from healthtrack.config import FOOTER  # noqa: E402

st.set_page_config(page_title="CapacityCompass: Find the strain. Free the capacity.", page_icon=":material/local_hospital:", layout="wide")

PAGES = ROOT / "app" / "app_pages"
page = st.navigation(
    {
        "": [
            st.Page(PAGES / "briefing.py", title="Board briefing", icon=":material/summarize:", default=True,
                    help="The four findings and the headline recommendation, each with its number and how it was measured."),
            st.Page(PAGES / "region.py", title="Your region", icon=":material/location_on:", url_path="region",
                    help="Pick a region: its strain, recovery and efficiency, what it owns vs shares with its country, and what to do."),
        ],
        "Evidence": [
            st.Page(PAGES / "compare.py", title="Compare regions", icon=":material/compare_arrows:", url_path="compare",
                    help="All 212 regions on the three questions: strain tiers, recovery per gauge, efficiency by country."),
            st.Page(PAGES / "impact.py", title="SDG 12 impact", icon=":material/eco:", url_path="impact",
                    help="Bed-days, patients, spend and environmental ranges from closing gaps to national peers, with cited factors."),
            st.Page(PAGES / "analyses.py", title="Required analyses", icon=":material/fact_check:", url_path="analyses",
                    help="The 14 analyses the organisers required, each with its number and chart."),
            st.Page(PAGES / "method.py", title="Method and limits", icon=":material/science:", url_path="method",
                    help="How every number was measured, what was tested, what is fragile, and what the data cannot say."),
        ],
    },
    position="top",
)
page.run()
st.divider()
st.caption(f":material/info: {FOOTER} All results are *in this scenario*; associations, not causes.")
