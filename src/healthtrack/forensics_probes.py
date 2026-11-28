"""Mission 2 deep probes: extremes, noise, persistence of region effects, shock timing, simulation artefacts."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from .config import ARTIFACTS, PERF_METRICS, WF_METRICS
from .data import performance_panel, workforce_panel

KEY = ["icu_occupancy_pct", "ed_4hr_pct", "elective_wait_weeks", "readmission_30d_pct",
       "avg_length_of_stay_days", "beds_per_1000", "health_spend_per_capita_usd"]


def extremes(pp, ww):
    out = {}
    for m in PERF_METRICS:
        g = pp.groupby("country_name")[m].mean().sort_values()
        out[m] = {"lowest_country": [g.index[0], round(g.iloc[0], 2)], "highest_country": [g.index[-1], round(g.iloc[-1], 2)]}
        top = pp.loc[pp[m].idxmax(), ["system_code", "year_quarter", m]]
        out[m]["max_row"] = top.astype(str).tolist()
    for m in WF_METRICS:
        g = ww.groupby("country_name")[m].mean().sort_values()
        out[m] = {"lowest_country": [g.index[0], round(g.iloc[0], 2)], "highest_country": [g.index[-1], round(g.iloc[-1], 2)]}
    return out


def robust_outliers(pp, m, k=5.0):
    """Peer-based outlier test. Residual = value minus its country-quarter mean minus the region's persistent
    offset, so trends, pandemic phases and stable region differences are removed. Tested on raw and log scales:
    a metric whose noise scales with level (multiplicative) flags spuriously on raw scale in high-level countries;
    one with additive noise flags spuriously on log scale at low levels (e.g. cancer in low-income countries).
    The appropriate scale is the one matching the noise structure, i.e. the one with fewer flags. Flags |z| > k."""
    res = {}
    scales = {"raw": pp[m]} | ({"log": np.log(pp[m])} if (pp[m] > 0).all() else {})
    for name, x in scales.items():
        d = x - x.groupby([pp.country_id, pp.date_id]).transform("mean")
        r = d - d.groupby(pp.system_id).transform("mean")
        z = (r - r.median()) / (1.4826 * (r - r.median()).abs().median())
        i = z.abs().idxmax()
        res[name] = {"n_flagged": int((z.abs() > k).sum()), "max_abs_z": round(float(z.abs().max()), 2),
                     "max_row": [pp.at[i, "system_code"], pp.at[i, "year_quarter"]]}
    res["noise_scale"] = min(res, key=lambda s: res[s]["n_flagged"])
    res["n_flagged_on_noise_scale"] = res[res["noise_scale"]]["n_flagged"]
    return res


def noise_and_persistence(pp, ww):
    """Quarter-to-quarter noise (pre-pandemic, detrended by region mean) and split-half reliability of region effects
    net of country (region mean minus country mean in 2018-19 vs 2023-24). Reliability tells us if region rankings
    within a country carry signal or are simulation noise."""
    out = {}
    pre = pp[pp.pandemic_phase == "Pre-Pandemic"]
    for m in KEY:
        resid = pre[m] - pre.groupby("system_id")[m].transform("mean")
        a = pp[pp.year.isin([2018, 2019])].groupby(["country_id", "system_id"])[m].mean()
        b = pp[pp.year.isin([2023, 2024])].groupby(["country_id", "system_id"])[m].mean()
        a_rel = a - a.groupby(level=0).transform("mean")
        b_rel = b - b.groupby(level=0).transform("mean")
        out[m] = {"pre_quarterly_noise_sd": round(float(resid.std()), 3),
                  "region_effect_sd_within_country": round(float(a_rel.std()), 3),
                  "split_half_r_region_within_country_2018_19_vs_2023_24": round(float(np.corrcoef(a_rel, b_rel)[0, 1]), 3),
                  "split_half_r_raw_region_level": round(float(np.corrcoef(a, b)[0, 1]), 3)}
    for m in ["vacancy_rate_pct", "burnout_index"]:
        a = ww[ww.survey_year.isin([2018, 2019])].groupby(["country_id", "system_id"])[m].mean()
        b = ww[ww.survey_year.isin([2023, 2024])].groupby(["country_id", "system_id"])[m].mean()
        a_rel = a - a.groupby(level=0).transform("mean"); b_rel = b - b.groupby(level=0).transform("mean")
        out[m] = {"region_effect_sd_within_country": round(float(a_rel.std()), 3),
                  "split_half_r_region_within_country_2018_19_vs_2023_24": round(float(np.corrcoef(a_rel, b_rel)[0, 1]), 3),
                  "split_half_r_raw_region_level": round(float(np.corrcoef(a, b)[0, 1]), 3)}
    return out


def shock_timing(pp):
    """Mean by quarter for acute-care metrics; quarter of worst value, overall."""
    q = pp.groupby("year_quarter")[["icu_occupancy_pct", "ed_4hr_pct", "elective_wait_weeks",
                                    "respiratory_illness_pct", "excess_mortality_per_100k",
                                    "readmission_30d_pct", "avg_length_of_stay_days",
                                    "beds_per_1000", "health_spend_per_capita_usd"]].mean().round(2)
    worst = {"icu_occupancy_pct": q.icu_occupancy_pct.idxmax(), "ed_4hr_pct": q.ed_4hr_pct.idxmin(),
             "elective_wait_weeks": q.elective_wait_weeks.idxmax(),
             "respiratory_illness_pct": q.respiratory_illness_pct.idxmax(),
             "excess_mortality_per_100k": q.excess_mortality_per_100k.idxmax()}
    # synchronicity: worst ED quarter per country
    ced = pp.groupby(["country_name", "year_quarter"]).ed_4hr_pct.mean().unstack()
    worst_by_country = ced.idxmin(axis=1).value_counts().to_dict()
    return {"by_quarter": q.to_dict("index"), "worst_quarter_overall": worst,
            "worst_ed_quarter_count_by_country": worst_by_country}


def shock_heterogeneity(pp):
    """Is the within-country spread of region shock sizes bigger than noise? Compare region-level shock
    (Acute mean minus Pre mean) SD within country against the SD expected from quarterly noise alone."""
    out = {}
    for m in ["icu_occupancy_pct", "ed_4hr_pct", "elective_wait_weeks"]:
        ph = pp.groupby(["country_id", "system_id", "pandemic_phase"])[m].mean().unstack()
        shock = ph["Acute Pandemic"] - ph["Pre-Pandemic"]
        rel = shock - shock.groupby(level=0).transform("mean")
        pre = pp[pp.pandemic_phase == "Pre-Pandemic"]
        noise = (pre[m] - pre.groupby("system_id")[m].transform("mean")).std()
        n_pre, n_acute = 9, 6
        expected = noise * np.sqrt(1 / n_pre + 1 / n_acute)
        post = ph["Post-Pandemic"] - ph["Pre-Pandemic"]
        post_rel = post - post.groupby(level=0).transform("mean")
        out[m] = {"mean_shock": round(float(shock.mean()), 2),
                  "within_country_sd_of_region_shock": round(float(rel.std()), 3),
                  "sd_expected_from_noise_alone": round(float(expected), 3),
                  "between_country_sd_of_shock": round(float(shock.groupby(level=0).mean().std()), 3),
                  "within_country_sd_of_post_vs_pre": round(float(post_rel.std()), 3),
                  "sd_expected_post_vs_pre_noise": round(float(noise * np.sqrt(1 / 9 + 1 / 8)), 3)}
    return out


def artefacts(pp, ww):
    out = {}
    # are beds and spend time-varying meaningfully?
    for m in ["beds_per_1000", "health_spend_per_capita_usd", "avg_length_of_stay_days"]:
        y = pp.groupby("year")[m].mean().round(2)
        out[f"{m}_by_year"] = y.to_dict()
    # does region population share relate to performance? (dictionary: no area gradient)
    reg = pp.groupby("system_id")[["population_thousands", "elective_wait_weeks", "icu_occupancy_pct"]].mean()
    out["corr_region_pop_vs_wait"] = round(float(reg.corr().loc["population_thousands", "elective_wait_weeks"]), 3)
    # hospitals_count consistency check: hospitals per 100k by country
    hs = pp.drop_duplicates("system_id")
    hs = hs.assign(hosp_per_100k=hs.hospitals_count / hs.population_thousands * 100)
    out["hospitals_per_100k_range_within_country_max"] = round(float(hs.groupby("country_name").hosp_per_100k.agg(lambda s: s.max() - s.min()).max()), 3)
    # workforce vs performance: do region workforce effects correlate with region performance effects?
    w = ww.groupby("system_id")[["vacancy_rate_pct", "burnout_index", "doctors_per_1000", "nurses_per_1000"]].mean()
    p = pp.groupby("system_id")[["elective_wait_weeks", "ed_4hr_pct", "icu_occupancy_pct", "readmission_30d_pct"]].mean()
    out["region_level_corr_workforce_vs_perf"] = w.join(p).corr().loc[w.columns, p.columns].round(2).to_dict()
    # yearly respiratory 2024 vs 2019
    out["excess_mortality_by_year"] = pp.groupby("year").excess_mortality_per_100k.mean().round(2).to_dict()
    return out


def run():
    pp, ww = performance_panel(), workforce_panel()
    res = {"extremes": extremes(pp, ww),
           "peer_outliers_k5": {m: robust_outliers(pp, m) for m in PERF_METRICS},
           "noise_and_persistence": noise_and_persistence(pp, ww),
           "shock_timing": shock_timing(pp),
           "shock_heterogeneity": shock_heterogeneity(pp),
           "artefacts": artefacts(pp, ww)}
    return res


def main():
    res = run()
    (ARTIFACTS / "forensics_probes.json").write_text(json.dumps(res, indent=2, default=str))
    r = dict(res); r["shock_timing"] = {k: v for k, v in res["shock_timing"].items() if k != "by_quarter"}
    print(json.dumps(r, indent=1, default=str))
    print(pd.DataFrame(res["shock_timing"]["by_quarter"]).T.to_string())


if __name__ == "__main__":
    main()
