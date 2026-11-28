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
    st.metric("Ambition case: typical region, bed-days releasable", f"{a['share_of_occupied_bed_days_pct']['median']:.1f}%", border=True,
              delta_description=f"10th–90th percentile {a['share_of_occupied_bed_days_pct']['p10']:.1f}–{a['share_of_occupied_bed_days_pct']['p90']:.1f}%",
              help="Median over 212 regions, best-regions benchmark.")
    st.metric("Against the national average instead", f"{imp['sensitivity_median_share_pct']['median|occ=central']:.1f}%", border=True,
              delta_description="the benchmark is a board choice about ambition")
    st.metric("From length of stay", f"{100 * imp['share_of_bed_days_from_los_lever']:.0f}%", border=True,
              delta_description="the rest from readmissions above benchmark")
    st.metric("Bed-days per 100,000 people (typical)", lib.fmt_int(a["bed_days_per_100k"]["median"]), border=True)

st.plotly_chart(lib.saved_figure("M10_impact_bed_days_by_country"), width="stretch", alt="Releasable bed-days by country, split by lever")

oc = imp["owned_case"]
ex = imp["uk_owned_example"]
with st.container(border=True):
    st.markdown(f"**Owned case (conservative).** {oc['regions_with_any_owned_gap']} of 212 regions are above their national average beyond noise "
                f"on length of stay ({oc['regions_with_owned_los_gap']}) or readmissions ({oc['regions_with_owned_readm_gap']}). Closing only that gap, "
                f"to the national average, releases a median **{oc['share_pct_among_owned_regions']['median']:.1f}%** of their occupied bed-days. "
                f"The figures above are the **ambition case**: every region to its country's best quartile.")
    st.markdown(f"**Worked example: {ex['system_code']}**, a UK region with both gaps (readmissions {ex['readm']:.1f}%, stay {ex['los']:.2f} days). "
                f"Owned case: about **{ex['owned_bed_days']:,.0f} bed-days a year**, ≈{ex['owned_beds_equiv']:,.0f} beds, **{ex['owned_admissions_if_refilled']:,.0f} "
                f"more admissions** if reused, capacity worth about **£{ex['cost_owned_gbp'] / 1e6:,.0f}m** at the NHS marginal excess-bed-day cost. "
                f"Only if that capacity were taken out of use: {ex['tco2e_owned_low_high'][0]:,}–{ex['tco2e_owned_low_high'][1]:,} tCO2e a year. "
                f"Ambition case: about {ex['ambition_bed_days']:,.0f} bed-days.")

st.subheader("Factors and their sources", anchor=False)
c = f["carbon_kgco2e_per_bed_day"]; cost = f["cost_per_bed_day"]
rows = [("Carbon", f"{c[k]['value']} kg CO2e per bed-day", c[k]["setting"], c[k]["source"] + (" (secondary: " + c[k]["verified_from"] + ")" if k != "central" else " (paper read)")) for k in ("low", "central", "high")]
rows += [("Solid waste", "5.5 kg per hospitalisation day", "US acute unit", f["solid_waste_kg_per_bed_day"]["central"]["source"]),
         ("Hazardous waste", "0.5 (high income) / 0.2 (low income) kg per bed per day", "WHO averages", f["hazardous_waste_kg_per_bed_per_day"]["high"]["source"]),
         ("Cost (UK)", f"£{cost['united_kingdom']['value']} per excess bed day", cost["united_kingdom"]["basis"], cost["united_kingdom"]["source"]),
         ("Cost (US)", f"USD {cost['united_states']['value']:,} per adjusted inpatient day", cost["united_states"]["basis"], cost["united_states"]["source"])]
st.dataframe(pd.DataFrame(rows, columns=["Factor", "Value", "Setting", "Source"]), hide_index=True, alt="Cited environmental and cost factors")
st.caption("Carbon values are three published settings, not a probability range, and are average footprints (they include building energy and "
           "capital): they apply only if capacity is taken out of use. Water and energy were not estimated: no source could be verified.")
