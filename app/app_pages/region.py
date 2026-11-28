import math

import lib
import streamlit as st

from healthtrack.advice import recommendations
from healthtrack.app_figures import region_trajectory, strain_components
from healthtrack.impact import COST, environmental, estimate, estimate_owned, factors

b = lib.board()
ids = b.sort_values(["country_name", "system_code"]).system_id.tolist()
default = int(b.loc[b.system_code == "GBR-R07", "system_id"].iloc[0])
sid = st.selectbox("Region", ids, index=ids.index(default), format_func=lambda i: lib.region_label(b, i), key="region",
                   bind="query-params", persist_state="session", help="Type to search by code or country.")
r = b.set_index("system_id").loc[sid]

st.title(f"{r.system_code}", anchor=False)
st.caption(f"{r.country_name} · {r.income_group} · population {r.population_thousands:,.0f} thousand · "
           f"{int(r.n_regions_in_country)} regions in the country · 2024 unless stated")

# ---------------------------------------------------------------- the three dials
with st.container(horizontal=True):
    st.metric("Q1 · Capacity strain", f"{r.strain:+.2f}", border=True,
              help="Equal-weighted standardised index of ICU occupancy, ED shortfall, elective waits, bed shortage and vacancy (0 = average region).",
              delta=str(r.strain_tier), delta_color="off",
              delta_description=f"rank {int(r.strain_rank)} of 212 · band {int(r.rank_p05)}–{int(r.rank_p95)} across weightings")
    ed_txt = f"{100 * r.ed_recovered_share:.0f}%"
    w = r.waits_recovered_share
    w_txt = "worse than at peak" if w < 0 else ("all" if w >= 1 else f"{100 * w:.0f}%")
    st.metric("Q2 · Recovery: ED lost ground recovered", ed_txt, border=True,
              delta=f"waits: {w_txt}", delta_color="off",
              delta_description=f"ED {r.ed_class.lower()}, waits {r.waits_class.lower()}, ICU {r.icu_class.lower()} (vs own 2018–19)",
              help="Share of the pandemic deterioration (worst phase vs 2018–19) undone by 2024. ED is not back anywhere: the ED gap is national by scenario design.")
    st.metric("Q3 · Readmissions vs national benchmark", f"{r.readm_2324:.1f}%", border=True,
              delta=f"{r.readm_2324 - r.readm_bench:+.1f} pts", delta_color="inverse",
              delta_description=f"benchmark {r.readm_bench:.1f}% (best regions in {r.country_name})",
              help="2023–24, shrinkage-adjusted; benchmark = country mean + pooled 25th-percentile offset.")
    st.metric("Q3 · Length of stay vs national benchmark", f"{r.los_2324:.2f} d", border=True,
              delta=f"{r.los_2324 - r.los_bench:+.2f} d", delta_color="inverse",
              delta_description=f"benchmark {r.los_bench:.2f} d",
              help="2023–24, shrinkage-adjusted. Country-level spend efficiency is on 'Compare regions'.")

# ---------------------------------------------------------------- own vs shared
st.subheader("What you own, and what you share with your country", anchor=False)
st.caption("Each card: your 2024 value; the arrow compares you with the average of your country's regions. "
           "Grey means the difference is within measurement noise (±2 standard errors).")
GAUGES = [("ed", "ED seen within 4 hours", "{:.1f}%", "pts", "normal"), ("waits", "Elective wait", "{:.1f} wk", "%", "inverse"),
          ("icu", "ICU occupancy", "{:.1f}%", "pts", "inverse"), ("readm", "30-day readmission", "{:.1f}%", "pts", "inverse"),
          ("los", "Length of stay", "{:.2f} d", "%", "inverse")]
with st.container(horizontal=True):
    for g, label, fmt, unit, colour in GAUGES:
        val, cm = r[f"{g}_value"], r[f"{g}_country_mean"]
        diff = (val - cm) if unit == "pts" else 100 * (val / cm - 1)
        beyond = bool(r[f"{g}_own_beyond_noise"])
        st.metric(label, fmt.format(val), delta=f"{diff:+.1f} {unit} vs national peers", border=True,
                  delta_color=colour if beyond else "off",
                  delta_description="beyond noise: yours to act on" if beyond else "within noise",
                  help=f"Country average {fmt.format(cm)}; your country sits {r[f'{g}_national_part']:+.1f} {unit} (signed, + = worse) from the all-region average.")

# ---------------------------------------------------------------- recommendations
st.subheader("What to do", anchor=False)
for rec in recommendations(r.to_dict()):
    with st.container(border=True):
        st.markdown(f"{rec['icon']} **{rec['kind']}: {rec['headline']}**")
        st.markdown(rec["evidence"])
        st.caption(rec["caveat"])

# ---------------------------------------------------------------- impact (live scenario)
st.subheader("Capacity your region could release (estimate)", anchor=False)
with st.container(horizontal=True, vertical_alignment="bottom"):
    occ = st.slider("Bed occupancy (assumption, not in the data)", 0.70, 0.90, 0.80, 0.05, format="%.2f", key="occ")
    bench = st.segmented_control("Case", ["Owned gaps only (to national average)", "Ambition: best regions (25th percentile)", "All gaps to national average"],
                                 default="Owned gaps only (to national average)", key="bench", required=True,
                                 help="Owned: only gaps above the national average beyond noise. Ambition: every gap to the country's best quartile.")
inp = lib.impact_inputs()
if bench.startswith("Owned"):
    est = estimate_owned(inp, occ).loc[sid]
else:
    est = estimate(inp, "best_quartile" if bench.startswith("Ambition") else "median", occ).loc[sid]
env = environmental(est.bed_days_total, factors(), r.income_group, occ)
with st.container(horizontal=True):
    st.metric("Bed-days released a year", lib.fmt_int(est.bed_days_total), border=True,
              help=f"{est.share_of_occupied_bed_days * 100:.1f}% of occupied bed-days: {lib.fmt_int(est.bed_days_los)} from length of stay, "
                   f"{lib.fmt_int(est.bed_days_readm)} from readmissions above benchmark.")
    st.metric("Beds' worth of capacity", lib.fmt_int(est.beds_equiv_freed), border=True)
    st.metric("More admissions if reused", lib.fmt_int(est.extra_admissions_if_refilled), border=True,
              help="If the released bed-days are refilled at the benchmark length of stay.")
    st.metric("Readmissions above benchmark", lib.fmt_int(est.readmissions_avoided), border=True)
    if r.country_name in COST:
        c = COST[r.country_name]
        sym = "£" if c["currency"] == "GBP" else "USD "
        st.metric("Value of capacity released", f"{sym}{est.bed_days_total * c['value'] / 1e6:,.0f}m", border=True,
                  help=f"Bed-days × {sym}{c['value']:,} per bed-day: {c['basis']}. Capacity value, not cash, unless spending falls.")
st.caption(f"Only if the equivalent of about {est.beds_equiv_freed:,.0f} beds were taken out of use: {env['tco2e_low']:,.0f}–{env['tco2e_high']:,.0f} tCO2e a year "
           f"(three published settings), about {env['solid_waste_t_central']:,.0f} t solid waste and {env['hazardous_waste_t_low']:,.0f}"
           f"{'' if math.isclose(env['hazardous_waste_t_low'], env['hazardous_waste_t_high']) else '–' + format(env['hazardous_waste_t_high'], ',.0f')} t hazardous waste. "
           "Spend is estimated only where a cited cost exists (UK, US). No case-mix data: part of a gap may be patient mix.")

# ---------------------------------------------------------------- charts
st.subheader("Trajectories and strain components", anchor=False)
view = st.segmented_control("Chart", ["ED 4-hour", "Elective waits", "Strain components"], default="ED 4-hour", key="chart", required=True)
p = lib.panel()
if view == "ED 4-hour":
    st.plotly_chart(region_trajectory(p, sid, "ed_4hr_pct", "ED patients seen within 4 hours, %"), width="stretch",
                    alt=f"ED 4-hour performance for {r.system_code} vs its country and all regions")
elif view == "Elective waits":
    st.plotly_chart(region_trajectory(p, sid, "elective_wait_weeks", "Median elective wait, weeks"), width="stretch",
                    alt=f"Elective waits for {r.system_code} vs its country and all regions")
else:
    st.plotly_chart(strain_components(b, sid), width="stretch", alt=f"Strain components for {r.system_code} vs its country average")
