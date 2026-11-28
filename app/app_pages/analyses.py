import re

import lib
import streamlit as st

ITEMS = {
    "A1 · ICU occupancy, Pre-Pandemic vs Acute": "A1_icu_by_country",
    "A2 · ED 4-hour performance, quarter by quarter": "A2_ed_quarterly",
    "A3 · Respiratory illness through the phases": "A3_respiratory",
    "B4 · Elective waits, 2019 vs 2021": "B4_waits_2019_2021",
    "B5 · Nordics and Germany, waits after 2021": "B5_nordic_germany_waits",
    "B6 · UK waits vs own 2019 and EU members": "B6_uk_vs_eu_waits",
    "C7 · UK vs EU spend per person": "C7_uk_vs_eu_spend",
    "D8 · Burnout year by year": "D8_burnout_by_year",
    "D9 · Vacancy vs burnout": "D9_vacancy_vs_burnout",
    "D10 · UK vs EU vacancy rates": "D10_uk_vs_eu_vacancy",
    "D11 · UK vs other high-income, burnout after 2022": "D11_uk_burnout_change",
    "E12 · Cardiovascular prevalence by WHO region": "E12_cardiovascular_who",
    "E13 · Diabetes prevalence by WHO region": "E13_diabetes_who",
    "E14 · Cancer incidence, high vs low income": "E14_cancer_income",
}

st.title("The 14 required analyses", anchor=False)
st.caption("Each item the organisers required, with its measured number. Full text and tables: reports/required_analyses.md.")
choice = st.selectbox("Analysis", list(ITEMS), key="analysis", bind="query-params")
code = choice.split(" ·")[0]
md = lib.report("required_analyses.md")
m = re.search(rf"### {code}\..*?\n(.*?)(?=\n### |\n## |\Z)", md, flags=re.S)
if m:
    text = re.sub(r"!\[.*?\]\(.*?\)", "", m.group(1)).strip()
    st.markdown(text)
st.plotly_chart(lib.saved_figure(ITEMS[choice]), width="stretch", alt=choice)
