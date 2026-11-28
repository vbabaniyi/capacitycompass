import lib
import pandas as pd
import streamlit as st

from healthtrack.impact import factors

imp = lib.artifact("impact_summary.json")
f = factors()
st.title("SDG 12 impact: capacity, spend and environment", anchor=False)
st.warning("The dataset has no supply, waste, procurement or emissions data. Everything on this page is a **proxy estimate** "
           "from length of stay and readmissions against the best regions in the same country.", title="Estimates, not measurements",
           icon=":material/warning:")

a = imp["all_212_regions"]
with st.container(horizontal=True):
    st.metric("Typical region: bed-days releasable", f"{a['share_of_occupied_bed_days_pct']['median']:.1f}%", border=True,
              delta_description=f"10th–90th percentile {a['share_of_occupied_bed_days_pct']['p10']:.1f}–{a['share_of_occupied_bed_days_pct']['p90']:.1f}%",
              help="Median over 212 regions, best-regions benchmark.")
    st.metric("Against the national average instead", f"{imp['sensitivity_median_share_pct']['median|occ=central']:.1f}%", border=True,
              delta_description="the benchmark is a board choice about ambition")
    st.metric("From length of stay", f"{100 * imp['share_of_bed_days_from_los_lever']:.0f}%", border=True,
              delta_description="the rest from readmissions above benchmark")
    st.metric("Bed-days per 100,000 people (typical)", lib.fmt_int(a["bed_days_per_100k"]["median"]), border=True)

st.plotly_chart(lib.saved_figure("M10_impact_bed_days_by_country"), width="stretch", alt="Releasable bed-days by country, split by lever")

ex = imp["uk_median_example"]
with st.container(border=True):
    st.markdown(f"**Worked example: {ex['system_code']}, the median UK region.** Readmissions {ex['readm']:.1f}% vs {ex['readm_bench']:.1f}%; "
                f"length of stay {ex['los']:.2f} vs {ex['los_bench']:.2f} days. About **{ex['bed_days_central']:,} bed-days a year** "
                f"(range {ex['bed_days_low_case']:,}–{ex['bed_days_high_case']:,}), **{ex['extra_admissions_if_refilled']:,} more admissions** if reused, "
                f"capacity worth **£{ex['cost_value'][1] / 1e6:,.0f}m** (£{ex['cost_value'][0] / 1e6:,.0f}m–£{ex['cost_value'][2] / 1e6:,.0f}m) at the NHS "
                f"marginal excess-bed-day cost. Only if ~{ex['beds_equiv_freed']:,.0f} beds were taken out of use: "
                f"{ex['if_beds_closed_tco2e_low_central_high'][0]:,}–{ex['if_beds_closed_tco2e_low_central_high'][2]:,} tCO2e a year.")

st.subheader("Factors and their sources", anchor=False)
c = f["carbon_kgco2e_per_bed_day"]; cost = f["cost_per_bed_day"]
rows = [("Carbon", f"{c[k]['value']} kg CO2e per bed-day", c[k]["setting"], c[k]["source"]) for k in ("low", "central", "high")]
rows += [("Solid waste", "5.5 kg per hospitalisation day", "US acute unit", f["solid_waste_kg_per_bed_day"]["central"]["source"]),
         ("Hazardous waste", "0.5 (high income) / 0.2 (low income) kg per bed per day", "WHO averages", f["hazardous_waste_kg_per_bed_per_day"]["high"]["source"]),
         ("Cost (UK)", f"£{cost['united_kingdom']['value']} per excess bed day", cost["united_kingdom"]["basis"], cost["united_kingdom"]["source"]),
         ("Cost (US)", f"USD {cost['united_states']['value']:,} per adjusted inpatient day", cost["united_states"]["basis"], cost["united_states"]["source"])]
st.dataframe(pd.DataFrame(rows, columns=["Factor", "Value", "Setting", "Source"]), hide_index=True, alt="Cited environmental and cost factors")
st.caption("Carbon values are three published settings, not a probability range, and are average footprints (they include building energy and "
           "capital): they apply only if capacity is taken out of use. Water and energy were not estimated: no source could be verified.")
