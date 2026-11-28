import re

import lib
import streamlit as st

st.title("Method and limits", anchor=False)
st.caption("How every number was measured, what was tested, what is fragile, and what this data cannot say.")

doc = st.segmented_control("Document", ["Robustness and responsible use", "Data quality", "Dataset", "Research strategy", "Impact method"],
                           default="Robustness and responsible use", key="doc", required=True)
files = {"Robustness and responsible use": "robustness_responsible_ai.md", "Data quality": "data_quality_report.md",
         "Dataset": "dataset_intelligence.md", "Research strategy": "research_strategy.md", "Impact method": "impact_assessment.md"}
text = re.sub(r"!\[.*?\]\(.*?\)", "", lib.report(files[doc]))
st.markdown(text)
