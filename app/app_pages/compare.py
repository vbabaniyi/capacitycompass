import lib
import streamlit as st

from healthtrack.app_figures import efficiency_scatter, recovery_distribution

b = lib.board()
st.title("Compare regions", anchor=False)
st.caption("All 212 regions on the brief's three questions. Strain and efficiency are shown as tiers and bands, because exact ranks depend on choices.")

with st.container(horizontal=True, vertical_alignment="bottom"):
    q = st.segmented_control("Question", ["Q1 Strain", "Q2 Recovery", "Q3 Efficiency"], default="Q1 Strain", key="q", required=True)
    countries = st.multiselect("Countries", sorted(b.country_name.unique()), key="countries", placeholder="All countries")
    income = st.pills("Income group", sorted(b.income_group.unique()), selection_mode="multi", key="income")
f = b
if countries:
    f = f[f.country_name.isin(countries)]
if income:
    f = f[f.income_group.isin(income)]
st.caption(f"{len(f)} regions shown")

if q == "Q1 Strain":
    ms = lib.artifact("models_summary.json")["Q1_strain"]
    ck = ms["checks_m12"]
    st.markdown(f"**Equal-weighted index of five standardised components** (0 = average region). {100 * ck['nested_share_between_countries']:.0f}% of the "
                f"differences are between countries. Exact ranks depend on the weights (median 90% band {ms['rank_robustness']['median_rank_interval_width_90']} places "
                f"across 2,000 weightings; {ck['noise_rank_interval_width_90_median']} places from measurement noise). Only "
                f"{len(ms['robust_high_regions'])} regions are high-strain under every weighting.")
    t = f[["system_code", "country_name", "income_group", "strain", "strain_tier", "strain_rank", "rank_p05", "rank_p95", "strain_vs_peers",
           "z_icu_occupancy", "z_ed_shortfall", "z_elective_wait", "z_bed_supply", "z_vacancy"]].sort_values("strain", ascending=False)
    st.dataframe(t, hide_index=True, alt="Strain index for each region with tier, rank band and components",
                 column_config={"system_code": "Region", "country_name": "Country", "income_group": "Income group",
                                "strain": st.column_config.NumberColumn("Strain", format="%+.2f"), "strain_tier": "Tier",
                                "strain_rank": "Rank", "rank_p05": "Best rank", "rank_p95": "Worst rank",
                                "strain_vs_peers": st.column_config.NumberColumn("vs national peers", format="%+.2f"),
                                "z_icu_occupancy": st.column_config.NumberColumn("ICU", format="%+.2f"),
                                "z_ed_shortfall": st.column_config.NumberColumn("ED shortfall", format="%+.2f"),
                                "z_elective_wait": st.column_config.NumberColumn("Waits", format="%+.2f"),
                                "z_bed_supply": st.column_config.NumberColumn("Bed shortage", format="%+.2f"),
                                "z_vacancy": st.column_config.NumberColumn("Vacancy", format="%+.2f")})
elif q == "Q2 Recovery":
    st.markdown("**Per gauge, against each region's own 2018–19 baseline.** ED is not back in any region (national by scenario design); "
                "elective waits is where regions differ. The primary number is the share of lost ground recovered.")
    st.plotly_chart(recovery_distribution(f), width="stretch", alt="Distribution of lost ground recovered for ED and elective waits")
    t = f[["system_code", "country_name", "ed_recovered_share", "ed_class", "waits_recovered_share", "waits_class", "icu_gap", "icu_class",
           "throughput_class", "throughput_label_stable"]].sort_values("waits_recovered_share")
    st.dataframe(t, hide_index=True, alt="Recovery per gauge for each region",
                 column_config={"system_code": "Region", "country_name": "Country",
                                "ed_recovered_share": st.column_config.ProgressColumn("ED lost ground recovered", format="percent", min_value=0, max_value=1),
                                "ed_class": "ED", "waits_recovered_share": st.column_config.NumberColumn("Waits lost ground recovered", format="percent"),
                                "waits_class": "Waits", "icu_gap": st.column_config.NumberColumn("ICU vs baseline (pts)", format="%+.1f"), "icu_class": "ICU",
                                "throughput_class": "Throughput (worse of ED, waits)", "throughput_label_stable": "Label stable across thresholds"})
else:
    ce = lib.country_efficiency()
    hl = countries[0] if len(countries) == 1 else None
    st.plotly_chart(efficiency_scatter(ce, hl), width="stretch", alt="Outcome without length of stay vs spend, 32 countries")
    st.markdown("**Within a country, spend barely differs between regions**, so efficiency for spend is judged between countries (above). "
                "Within a country, efficiency is read from readmissions and length of stay against the best national peers:")
    t = f[["system_code", "country_name", "readm_2324", "readm_bench", "readm_gap_pts", "los_2324", "los_bench", "los_gap_days",
           "share_of_occupied_bed_days"]].sort_values("share_of_occupied_bed_days", ascending=False)
    st.dataframe(t, hide_index=True, alt="Readmission and length of stay gaps to national benchmark per region",
                 column_config={"system_code": "Region", "country_name": "Country",
                                "readm_2324": st.column_config.NumberColumn("Readmission %", format="%.1f"),
                                "readm_bench": st.column_config.NumberColumn("Benchmark %", format="%.1f"),
                                "readm_gap_pts": st.column_config.NumberColumn("Gap (pts)", format="%.2f"),
                                "los_2324": st.column_config.NumberColumn("Stay (days)", format="%.2f"),
                                "los_bench": st.column_config.NumberColumn("Benchmark (days)", format="%.2f"),
                                "los_gap_days": st.column_config.NumberColumn("Gap (days)", format="%.2f"),
                                "share_of_occupied_bed_days": st.column_config.ProgressColumn("Bed-days releasable", format="percent", min_value=0, max_value=0.2)})
