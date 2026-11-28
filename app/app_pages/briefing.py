import lib
import streamlit as st

from healthtrack.app_figures import signature_ownership

sc = lib.artifact("strategy_checks.json")
vc = lib.artifact("variance_components.json")
imp = lib.artifact("impact_summary.json")
ms = lib.artifact("models_summary.json")
b = lib.board()

ed_gap, ed_ci = sc["gauges"]["mean_with_country_boot_ci"]["ed_late_gap"]
ed_rng = sc["gauges"]["country_ranges"]["ed_late_gap"]
w_ratio = sc["gauges"]["mean_with_country_boot_ci"]["wait_late_ratio"][0]
own = {m: int(100 * v["level_2024"]["regional_share"] + 0.5) for m, v in vc.items()}  # round half up (matches charts)
typ = imp["all_212_regions"]["share_of_occupied_bed_days_pct"]["median"]
ex = imp["uk_median_example"]
robust_high = ms["Q1_strain"]["robust_high_regions"]

st.title("What your region owns", anchor=False)
st.caption("Healthcare operations analysis for a regional health authority board · 212 regions in 32 countries, 2018–2024 · "
           "synthetic Health Track scenario")

with st.container(horizontal=True):
    st.metric("Countries with ED 4-hour back to 2018–19", "0 of 32", border=True,
              help=f"2024 vs 2018–19 mean, any tolerance from ±2 to ±5 points. Mean gap {ed_gap:.1f} pts (95% CI {ed_ci[0]:.1f} to {ed_ci[1]:.1f}).")
    st.metric("Elective waits vs 2018–19", f"×{w_ratio:.2f}", border=True, help="Mean over 212 regions of 2024 ÷ own 2018–19 median wait.")
    st.metric("Readmission differences the region owns", f"{own['readmission_30d_pct']}%", border=True,
              help="Share of the difference between regions in 2024 that is regional rather than national (nested variance components, noise removed).")
    st.metric("ED differences the region owns", f"{own['ed_4hr_pct']}%", border=True, help="Same measure for ED 4-hour performance.")
    st.metric("Bed-days a typical region could release", f"{typ:.1f}%", border=True,
              help="Median over 212 regions: matching the best regions in its own country on length of stay and readmissions (estimate).")

st.info(f"**Read every gauge against your national peers, and act where your region owns the gap.** For ED, waits and ICU, "
        f"about {100 - own['ed_4hr_pct']}% of the difference between regions is national: a regional catch-up programme will not "
        f"outpace the country. Readmissions and length of stay against the best regions in your own country are yours to act on: "
        f"for a typical UK region ({ex['system_code']}) that is about {ex['bed_days_central']:,} bed-days a year, roughly "
        f"{ex['beds_equiv_freed']:,.0f} beds' worth, or {ex['extra_admissions_if_refilled']:,} more admissions (estimate).",
        title="Headline recommendation", icon=":material/lightbulb:")

st.plotly_chart(signature_ownership(), width="stretch", config={"displaylogo": False},
                alt="Readmissions are mostly regional; ED, waits and ICU are mostly national")

st.subheader("Four findings, each with its number", anchor=False)
cols = st.columns(2, border=True)
with cols[0]:
    st.markdown(f"**1. Demand has normalised; throughput has not.** ICU occupancy is back near its 2018–19 level, but ED 4-hour "
                f"performance is below it in all 32 countries, by {abs(ed_rng[1]):.1f} to {abs(ed_rng[0]):.1f} points (mean {ed_gap:.1f}). ED's worst "
                f"quarter was 2022 Q3 (64.6%), in the Recovery phase, not the acute pandemic.")
    st.caption("Measured: 2024 mean vs each region's 2018–19 mean; country = mean of its regions; CI by bootstrap over countries.")
with cols[1]:
    st.markdown(f"**2. Most of a region's position is national; readmissions are its own.** Of the difference between regions in 2024, "
                f"the region's own share is {own['ed_4hr_pct']}% for ED, {own['elective_wait_weeks']}% for waits, {own['icu_occupancy_pct']}% for ICU and "
                f"{own['avg_length_of_stay_days']}% for length of stay, but {own['readmission_30d_pct']}% for readmissions (about 42% if regions are weighted by population).")
    st.caption("Measured: nested variance components (country / region / quarterly noise), validated on simulated data; stable 2022–2024.")
cols2 = st.columns(2, border=True)
with cols2[0]:
    st.markdown(f"**3. Closing gaps to national peers releases capacity, mostly through length of stay.** A typical region would release "
                f"{typ:.1f}% of its occupied bed-days ({imp['sensitivity_median_share_pct']['median|occ=central']:.1f}% against the national average "
                f"instead of the best regions); {100 * imp['share_of_bed_days_from_los_lever']:.0f}% of it from length of stay.")
    st.caption("Estimate: occupancy assumed 70–90%; benchmarks shrinkage-adjusted; no case-mix data; capacity, not cash, unless beds close.")
with cols2[1]:
    st.markdown(f"**4. Nothing we measured predicts recovery or explains strain within a country.** Pre-pandemic load, spending, "
                f"vacancies and burnout: 0 of 32 tested associations survive correction for multiple testing. Strain ranks depend on the "
                f"weights; only {len(robust_high)} regions are high-strain under every weighting ({', '.join(robust_high)}).")
    st.caption("Measured: country-clustered regressions, income-adjusted between countries, BH-FDR; 2,000 random strain weightings.")

st.page_link("app_pages/region.py", label="Open your region's view", icon=":material/arrow_forward:")
