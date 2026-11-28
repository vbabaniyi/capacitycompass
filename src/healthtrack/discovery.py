"""Mission 3 discovery probes: quick, exploratory tests of candidate research questions.
Exploratory only: results here choose the story; confirmatory versions are rebuilt in later missions."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

from .config import ARTIFACTS
from .data import performance_panel, workforce_panel

BASE_YEARS = [2018, 2019]  # D010
LATE_YEARS = [2024]


def within(df, cols, by="country_id"):
    return df[cols] - df.groupby(by)[cols].transform("mean")


def cluster_ols(formula, df, cluster="country_id"):
    m = smf.ols(formula, df).fit(cov_type="cluster", cov_kwds={"groups": df[cluster]})
    return m


def region_table(pp, ww):
    base = pp[pp.year.isin(BASE_YEARS)].groupby("system_id")
    late = pp[pp.year.isin(LATE_YEARS)].groupby("system_id")
    acute = pp[pp.pandemic_phase == "Acute Pandemic"].groupby("system_id")
    cols = ["icu_occupancy_pct", "ed_4hr_pct", "elective_wait_weeks", "readmission_30d_pct",
            "avg_length_of_stay_days", "beds_per_1000", "health_spend_per_capita_usd"]
    r = base[cols].mean().add_prefix("base_").join(late[cols].mean().add_prefix("late_")).join(
        acute[cols].mean().add_prefix("acute_"))
    r = r.join(pp.drop_duplicates("system_id").set_index("system_id")[
        ["country_id", "country_name", "system_code", "income_group", "population_thousands"]])
    wb = ww[ww.survey_year.isin(BASE_YEARS)].groupby("system_id")[["vacancy_rate_pct", "burnout_index", "doctors_per_1000", "nurses_per_1000"]].mean().add_prefix("base_")
    wl = ww[ww.survey_year.isin(LATE_YEARS)].groupby("system_id")[["vacancy_rate_pct", "burnout_index"]].mean().add_prefix("late_")
    r = r.join(wb).join(wl)
    r["wait_shock_ratio"] = r.acute_elective_wait_weeks / r.base_elective_wait_weeks
    r["wait_late_ratio"] = r.late_elective_wait_weeks / r.base_elective_wait_weeks
    r["ed_late_gap"] = r.late_ed_4hr_pct - r.base_ed_4hr_pct
    r["icu_late_gap"] = r.late_icu_occupancy_pct - r.base_icu_occupancy_pct
    r["wait_recovered_share"] = (r.acute_elective_wait_weeks - r.late_elective_wait_weeks) / (
        r.acute_elective_wait_weeks - r.base_elective_wait_weeks)
    return r


def run():
    pp, ww = performance_panel(), workforce_panel()
    r = region_table(pp, ww)
    out = {}

    # C1 recovery distribution (waits, ED, ICU at 2024 vs 2018-19)
    out["C1_recovery_distribution"] = {
        "wait_late_ratio_quantiles": r.wait_late_ratio.quantile([.05, .25, .5, .75, .95]).round(3).to_dict(),
        "share_regions_wait_within_10pct_of_base": round(float((r.wait_late_ratio <= 1.10).mean()), 3),
        "ed_late_gap_quantiles": r.ed_late_gap.quantile([.05, .25, .5, .75, .95]).round(2).to_dict(),
        "share_regions_ed_within_2pts": round(float((r.ed_late_gap >= -2).mean()), 3),
        "icu_late_gap_quantiles": r.icu_late_gap.quantile([.05, .5, .95]).round(2).to_dict(),
        "share_regions_icu_within_2pts": round(float((r.icu_late_gap <= 2).mean()), 3),
        "wait_recovered_share_quantiles": r.wait_recovered_share.quantile([.05, .25, .5, .75, .95]).round(3).to_dict(),
    }

    # C2 "running hot": does pre-pandemic strain predict a bigger shock / worse recovery? within country
    d = r.copy()
    for c in ["base_icu_occupancy_pct", "base_elective_wait_weeks", "base_vacancy_rate_pct", "wait_shock_ratio",
              "wait_late_ratio", "ed_late_gap", "base_beds_per_1000", "base_nurses_per_1000", "base_doctors_per_1000"]:
        d[c + "_w"] = within(d, [c])[c]
    res = {}
    for y, x in [("wait_late_ratio", "base_icu_occupancy_pct"), ("wait_late_ratio", "base_elective_wait_weeks"),
                 ("wait_late_ratio", "base_vacancy_rate_pct"), ("wait_shock_ratio", "base_icu_occupancy_pct"),
                 ("wait_shock_ratio", "base_vacancy_rate_pct"), ("ed_late_gap", "base_vacancy_rate_pct"),
                 ("wait_late_ratio", "wait_shock_ratio")]:
        m = cluster_ols(f"{y}_w ~ {x}_w", d)
        res[f"{y} ~ {x} (within country)"] = {"coef": round(m.params.iloc[1], 4), "p": round(m.pvalues.iloc[1], 4),
                                              "r_within": round(float(d[y + "_w"].corr(d[x + "_w"])), 3)}
        mb = cluster_ols(f"{y} ~ {x}", d)
        res[f"{y} ~ {x} (pooled)"] = {"coef": round(mb.params.iloc[1], 4), "p": round(mb.pvalues.iloc[1], 4),
                                      "r": round(float(d[y].corr(d[x])), 3)}
    # between-country version
    cm = d.groupby("country_id")[["wait_shock_ratio", "wait_late_ratio", "base_beds_per_1000", "base_nurses_per_1000",
                                  "base_doctors_per_1000", "base_icu_occupancy_pct", "base_health_spend_per_capita_usd"]].mean()
    res["between_country_corr"] = cm.corr().loc[["wait_shock_ratio", "wait_late_ratio"]].round(2).to_dict()
    out["C2_running_hot"] = res

    # C3 LOS vs readmission trade-off within country (region means and region-quarter within-region)
    rr = pp.groupby("system_id")[["avg_length_of_stay_days", "readmission_30d_pct", "country_id"]].mean()
    rw = within(rr, ["avg_length_of_stay_days", "readmission_30d_pct"])
    rr["los_w"], rr["readm_w"] = rw.avg_length_of_stay_days, rw.readmission_30d_pct
    m = cluster_ols("readm_w ~ los_w", rr)
    q = pp.copy()
    q["los_wr"] = q.avg_length_of_stay_days - q.groupby("system_id").avg_length_of_stay_days.transform("mean")
    q["readm_wr"] = q.readmission_30d_pct - q.groupby("system_id").readmission_30d_pct.transform("mean")
    m2 = cluster_ols("readm_wr ~ los_wr", q)
    out["C3_los_readmission"] = {"region_level_within_country": {"coef": round(m.params.iloc[1], 3), "p": round(m.pvalues.iloc[1], 4),
                                                                 "r": round(float(rr.los_w.corr(rr.readm_w)), 3)},
                                 "within_region_over_time": {"coef": round(m2.params.iloc[1], 3), "p": round(m2.pvalues.iloc[1], 4)},
                                 "pooled_region_r": round(float(rr.avg_length_of_stay_days.corr(rr.readmission_30d_pct)), 3)}

    # C4 spend vs outcomes: across countries and within country
    sp = pp.groupby("system_id")[["health_spend_per_capita_usd", "elective_wait_weeks", "ed_4hr_pct", "readmission_30d_pct",
                                  "avg_length_of_stay_days", "country_id"]].mean()
    sp["log_spend"] = np.log(sp.health_spend_per_capita_usd)
    c4 = {}
    for y in ["elective_wait_weeks", "ed_4hr_pct", "readmission_30d_pct", "avg_length_of_stay_days"]:
        cmn = sp.groupby("country_id")[[y, "log_spend"]].mean()
        wd = within(sp, [y, "log_spend"])
        c4[y] = {"between_country_r_logspend": round(float(cmn.corr().iloc[0, 1]), 3),
                 "within_country_r_logspend": round(float(wd.corr().iloc[0, 1]), 3)}
    hi = sp.join(pp.drop_duplicates("system_id").set_index("system_id").income_group)
    hi = hi[hi.income_group == "High income"]
    cmn = hi.groupby("country_id")[["log_spend", "elective_wait_weeks", "ed_4hr_pct", "readmission_30d_pct"]].mean()
    c4["high_income_between_country_r"] = cmn.corr().loc["log_spend"].round(3).to_dict()
    c4["spend_region_cv_within_country_median"] = round(float(
        pp.groupby(["country_id", "system_id"]).health_spend_per_capita_usd.mean().groupby(level=0).agg(lambda s: s.std() / s.mean()).median()), 4)
    out["C4_spend_outcomes"] = c4

    # C5 workforce: vacancy vs burnout (region-year), within-region over time; lag to next-year performance
    w = ww.copy()
    out["C5_burnout_by_year"] = w.groupby("survey_year").burnout_index.mean().round(2).to_dict()
    out["C5_vacancy_by_year"] = w.groupby("survey_year").vacancy_rate_pct.mean().round(2).to_dict()
    w["vac_wr"] = w.vacancy_rate_pct - w.groupby("system_id").vacancy_rate_pct.transform("mean")
    w["burn_wr"] = w.burnout_index - w.groupby("system_id").burnout_index.transform("mean")
    yr = w.groupby("survey_year")[["vacancy_rate_pct", "burnout_index"]].transform("mean")
    w["vac_wry"] = w.vacancy_rate_pct - yr.vacancy_rate_pct
    w["burn_wry"] = w.burnout_index - yr.burnout_index
    w["vac_twfe"] = w.vac_wry - w.groupby("system_id").vac_wry.transform("mean")
    w["burn_twfe"] = w.burn_wry - w.groupby("system_id").burn_wry.transform("mean")
    out["C5_vacancy_burnout"] = {
        "pooled_r": round(float(w.vacancy_rate_pct.corr(w.burnout_index)), 3),
        "within_region_r": round(float(w.vac_wr.corr(w.burn_wr)), 3),
        "two_way_FE_r (net of region and year)": round(float(w.vac_twfe.corr(w.burn_twfe)), 3),
        "between_region_r": round(float(w.groupby("system_id")[["vacancy_rate_pct", "burnout_index"]].mean().corr().iloc[0, 1]), 3),
    }
    # vacancy year t -> annual performance year t+1 (two-way FE)
    ann = pp.groupby(["system_id", "year"])[["elective_wait_weeks", "ed_4hr_pct", "icu_occupancy_pct", "readmission_30d_pct"]].mean().reset_index()
    j = w[["system_id", "survey_year", "vacancy_rate_pct", "burnout_index", "country_id"]].assign(year=lambda x: x.survey_year + 1).merge(ann, on=["system_id", "year"])
    lag = {}
    for y in ["elective_wait_weeks", "ed_4hr_pct", "readmission_30d_pct"]:
        for x in ["vacancy_rate_pct", "burnout_index"]:
            mm = smf.ols(f"{y} ~ {x} + C(system_id) + C(year)", j).fit(cov_type="cluster", cov_kwds={"groups": j.country_id})
            lag[f"{y}(t+1) ~ {x}(t) twoway FE"] = {"coef": round(mm.params[x], 4), "p": round(mm.pvalues[x], 4)}
    out["C5_lagged_workforce_to_performance"] = lag

    # C6 do strain, recovery, efficiency agree? (crude prototypes, within-country z)
    z = lambda s: (s - s.mean()) / s.std()
    proto = pd.DataFrame(index=r.index)
    proto["strain_late"] = z(r.late_icu_occupancy_pct) - z(r.late_ed_4hr_pct) + z(r.late_elective_wait_weeks)
    proto["recovery_bad"] = z(r.wait_late_ratio) - z(r.ed_late_gap) + z(r.icu_late_gap)
    proto["inefficiency"] = z(r.late_readmission_30d_pct) + z(r.late_avg_length_of_stay_days)
    proto["country_id"] = r.country_id
    pw = within(proto, ["strain_late", "recovery_bad", "inefficiency"])
    out["C6_index_agreement"] = {"pooled": proto[["strain_late", "recovery_bad", "inefficiency"]].corr().round(2).to_dict(),
                                 "within_country": pw.corr().round(2).to_dict()}

    # C7 what share of 2024 strain is "inherited" (pre-pandemic) vs "pandemic legacy"
    for m in ["elective_wait_weeks", "ed_4hr_pct", "icu_occupancy_pct"]:
        out.setdefault("C7_persistence_base_to_late_r", {})[m] = {
            "pooled": round(float(r[f"base_{m}"].corr(r[f"late_{m}"])), 3),
            "within_country": round(float(within(r, [f"base_{m}"])[f"base_{m}"].corr(within(r, [f"late_{m}"])[f"late_{m}"])), 3)}

    # C8 bed-days tied up by within-country excess LOS (rough sizing, region vs national median)
    late = pp[pp.year == 2024].groupby(["country_id", "system_id"]).agg(los=("avg_length_of_stay_days", "mean"),
                                                                       beds=("beds_per_1000", "mean"),
                                                                       pop=("population_thousands", "first")).reset_index()
    late["nat_med"] = late.groupby("country_id").los.transform("median")
    late["excess_share"] = (late.los - late.nat_med).clip(lower=0) / late.los
    late["beds_total"] = late.beds * late["pop"]  # beds (pop in thousands x per 1000)
    late["beds_equiv_released"] = late.beds_total * late.excess_share  # if occupancy constant: bed capacity freed
    inc = pp.drop_duplicates("system_id").set_index("system_id").income_group
    late["inc"] = late.system_id.map(inc)
    late["inc_med"] = late.groupby("inc").los.transform("median")
    late["excess_share_inc"] = (late.los - late.inc_med).clip(lower=0) / late.los
    late["beds_equiv_inc"] = late.beds_total * late.excess_share_inc
    late["cname"] = late.system_id.map(pp.drop_duplicates("system_id").set_index("system_id").country_name)
    out["C8_excess_los_sizing_2024"] = {
        "within_country_beds_equiv_total": round(float(late.beds_equiv_released.sum()), 0),
        "within_country_share_of_beds": round(float(late.beds_equiv_released.sum() / late.beds_total.sum()), 4),
        "income_group_beds_equiv_total": round(float(late.beds_equiv_inc.sum()), 0),
        "income_group_top3_countries_share": round(float(late.groupby("cname").beds_equiv_inc.sum().nlargest(3).sum() / late.beds_equiv_inc.sum()), 3),
        "income_group_top3": late.groupby("cname").beds_equiv_inc.sum().nlargest(3).round(0).to_dict(),
    }
    # C9 recovery contradiction: ICU back within 2 pts but ED still > 5 pts below baseline
    contra = (r.icu_late_gap <= 2) & (r.ed_late_gap <= -5)
    out["C9_icu_recovered_ed_not"] = {"n": int(contra.sum()), "share": round(float(contra.mean()), 3)}

    # C10 workforce-ED hypothesis: did countries/regions whose workforce deteriorated more see bigger ED falls?
    # change 2018-19 -> 2022 (ED) vs 2018-19 -> 2021-22 surveys (workforce)
    e = pd.DataFrame({
        "d_ed": pp[pp.year == 2022].groupby("country_id").ed_4hr_pct.mean() - pp[pp.year.isin(BASE_YEARS)].groupby("country_id").ed_4hr_pct.mean()})
    for m in ["burnout_index", "vacancy_rate_pct"]:
        e["d_" + m] = (ww[ww.survey_year.isin([2021, 2022])].groupby("country_id")[m].mean()
                       - ww[ww.survey_year.isin(BASE_YEARS)].groupby("country_id")[m].mean())
    mc = smf.ols("d_ed ~ d_burnout_index + d_vacancy_rate_pct", e).fit(cov_type="HC3")
    rr = pd.DataFrame({"d_ed": pp[pp.year == 2022].groupby("system_id").ed_4hr_pct.mean()
                       - pp[pp.year.isin(BASE_YEARS)].groupby("system_id").ed_4hr_pct.mean()})
    for m in ["burnout_index", "vacancy_rate_pct"]:
        rr["d_" + m] = (ww[ww.survey_year.isin([2021, 2022])].groupby("system_id")[m].mean()
                        - ww[ww.survey_year.isin(BASE_YEARS)].groupby("system_id")[m].mean())
    rr["country_id"] = r.country_id
    rw = within(rr, ["d_ed", "d_burnout_index", "d_vacancy_rate_pct"]); rw["country_id"] = rr.country_id
    mw = cluster_ols("d_ed ~ d_burnout_index + d_vacancy_rate_pct", rw)
    out["C10_workforce_ed_hypothesis"] = {
        "between_country_r": {"burnout": round(float(e.d_ed.corr(e.d_burnout_index)), 3),
                              "vacancy": round(float(e.d_ed.corr(e.d_vacancy_rate_pct)), 3)},
        "between_country_ols": {k: [round(mc.params[k], 3), round(mc.pvalues[k], 4)] for k in ["d_burnout_index", "d_vacancy_rate_pct"]},
        "within_country_ols_clustered": {k: [round(mw.params[k], 3), round(mw.pvalues[k], 4)] for k in ["d_burnout_index", "d_vacancy_rate_pct"]},
        "verdict": "rejected: shared 2022 peak is a calendar coincidence; sign opposite to hypothesis between countries, null within",
    }
    return out, r


def main():
    out, r = run()
    (ARTIFACTS / "discovery_probes.json").write_text(json.dumps(out, indent=2, default=str))
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main()
