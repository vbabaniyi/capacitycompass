import lib
import streamlit as st

from healthtrack.app_figures import signature_ownership

sc = lib.artifact("strategy_checks.json")
vc = lib.artifact("variance_components.json")
imp = lib.artifact("impact_summary.json")
ms = lib.artifact("models_summary.json")
fr = lib.artifact("flagship_robustness.json")

ed_gap, ed_ci = sc["gauges"]["mean_with_country_boot_ci"]["ed_late_gap"]
ed_rng = sc["gauges"]["country_ranges"]["ed_late_gap"]
w_ratio = sc["gauges"]["mean_with_country_boot_ci"]["wait_late_ratio"][0]
own = {m: int(100 * v["level_2024"]["regional_share"] + 0.5) for m, v in vc.items()}  # round half up (matches charts)
wt = fr["raw_within_share_2024_weighting_isolated"]
oc = imp["owned_case"]
ex = imp["uk_owned_example"]
robust_high = ms["Q1_strain"]["robust_high_regions"]


def r2(x):
    from math import floor, log10
    return 0 if x == 0 else round(x, -int(floor(log10(abs(x)))) + 1)


st.title("CapacityCompass", anchor=False)
st.subheader("Find the strain. Free the capacity. What your region owns vs what it shares with its country.", anchor=False)
st.caption("Healthcare operations analysis for a regional health authority board · 212 regions in 32 countries, 2018–2024 · "
           "synthetic Health Track scenario: the numbers describe this scenario; the method transfers")

with st.container(horizontal=True):
    st.metric("Countries with ED 4-hour back to 2018–19", "0 of 32", border=True,
              help=f"2024 vs 2018–19 mean, at every tolerance from ±2 to ±5 points. Mean gap {ed_gap:.1f} pts (95% CI {ed_ci[0]:.1f} to {ed_ci[1]:.1f}).")
    st.metric("Elective waits vs 2018–19", f"×{w_ratio:.2f}", border=True, help="Mean over 212 regions of 2024 ÷ own 2018–19 median wait.")
    st.metric("Readmission differences the region owns", f"{own['readmission_30d_pct']}%", border=True,
              help=f"Share of 2024 between-region differences that is regional (noise removed, regions counted equally). "
                   f"Counting people instead (raw shares): {100 * wt['readm']['unweighted']:.0f}% → {100 * wt['readm']['population_weighted']:.0f}%.")
    st.metric("ED differences the region owns", f"{own['ed_4hr_pct']}%", border=True, help="Same measure for ED 4-hour performance.")
    st.metric("Regions that own a capacity gap", f"{oc['regions_with_any_owned_gap']} of 212", border=True,
              help=f"Length of stay ({oc['regions_with_owned_los_gap']}) or readmissions ({oc['regions_with_owned_readm_gap']}) above the national "
                   f"average beyond noise; closing it releases a median {oc['share_pct_among_owned_regions']['median']:.1f}% of their bed-days (estimate).")

st.info(f"**Read every gauge against your national peers, and act where your region owns the gap.** For ED, waits and ICU, "
        f"86–87% of the difference between regions is national: a regional catch-up programme will not outpace the country. "
        f"Length of stay and readmissions above your national average are yours to act on: for {ex['system_code']}, a UK region "
        f"with both gaps, closing them is about {r2(ex['owned_bed_days']):,.0f} bed-days a year, roughly {r2(ex['owned_beds_equiv']):,.0f} beds' "
        f"worth, or {r2(ex['owned_admissions_if_refilled']):,.0f} more admissions (estimate).",
        title="Headline recommendation", icon=":material/lightbulb:")

st.plotly_chart(signature_ownership(), width="stretch", config={"displaylogo": False},
                alt="Readmissions are mostly regional; ED, waits and ICU are mostly national")

st.subheader("Four findings, each with its number", anchor=False)
cols = st.columns(2, border=True)
with cols[0]:
    st.markdown(f"**1. ICU occupancy is back; ED timeliness is not.** ICU occupancy (a utilisation measure) is within ±2 points of "
                f"its 2018–19 level in all 32 countries, but ED 4-hour performance is below it in all 32, by {abs(ed_rng[1]):.1f} to "
                f"{abs(ed_rng[0]):.1f} points (mean {ed_gap:.1f}). ED's worst quarter was 2022 Q3 (64.6%), in the Recovery phase.")
    st.caption("Measured: 2024 mean vs each region's 2018–19 mean; country = mean of its regions; CI by bootstrap over countries.")
with cols[1]:
    st.markdown(f"**2. Most of a region's position is shared with its country; readmissions are the most its own.** The region's own "
                f"share of 2024 differences is {own['ed_4hr_pct']}% for ED, {own['elective_wait_weeks']}% for waits, {own['icu_occupancy_pct']}% "
                f"for ICU, {own['avg_length_of_stay_days']}% for length of stay and {own['readmission_30d_pct']}% for readmissions "
                f"({100 * wt['readm']['population_weighted']:.0f}% if people rather than regions are counted).")
    st.caption("Measured: nested variance components, validated on simulated data; shuffling regions across countries gives ~98% regional (placebo).")
cols2 = st.columns(2, border=True)
with cols2[0]:
    st.markdown(f"**3. Owned gaps release capacity, mostly through length of stay.** {oc['regions_with_any_owned_gap']} of 212 regions are "
                f"above their national average beyond noise on length of stay or readmissions; closing that gap releases a median "
                f"{oc['share_pct_among_owned_regions']['median']:.1f}% of their occupied bed-days, {100 * imp['share_of_bed_days_from_los_lever']:.0f}% "
                f"of it through length of stay.")
    st.caption("Estimate: occupancy assumed 70–90%; shrinkage-adjusted rates; no case-mix data; capacity, not cash, unless beds close.")
with cols2[1]:
    st.markdown(f"**4. No pre-pandemic, spending or workforce measure explains recovery or strain within a country.** 0 of 32 "
                f"confirmatory associations survive correction for multiple testing. Strain ranks depend on the weights: "
                f"{len(robust_high)} regions stay in the most-strained quarter in at least 95% of weightings ({', '.join(robust_high)}).")
    st.caption("Measured: country-clustered regressions, income-adjusted between countries, BH-FDR; 2,000 random strain weightings.")

st.page_link("app_pages/region.py", label="Open your region's view", icon=":material/arrow_forward:")
