"""Missions 1-2: dataset intelligence manifest and data-quality checks. Every check is executed, not asserted."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from .config import ARTIFACTS, PERF_METRICS, WF_METRICS
from .data import load_all, performance_panel, workforce_panel

PLAUSIBLE = {  # physically possible ranges (not "typical" ranges)
    "beds_per_1000": (0, 20), "icu_occupancy_pct": (0, 100), "ed_4hr_pct": (0, 100),
    "elective_wait_weeks": (0, 104), "excess_mortality_per_100k": (-200, 500), "mortality_per_1000": (0, 30),
    "readmission_30d_pct": (0, 100), "avg_length_of_stay_days": (0, 60),
    "cardiovascular_prevalence_pct": (0, 100), "diabetes_prevalence_pct": (0, 100),
    "cancer_incidence_per_100k": (0, 3000), "respiratory_illness_pct": (0, 100),
    "health_spend_per_capita_usd": (0, 20000), "doctors_per_1000": (0, 15), "nurses_per_1000": (0, 30),
    "vacancy_rate_pct": (0, 100), "burnout_index": (0, 100), "international_recruit_pct": (0, 100),
}


def run() -> dict:
    t = load_all()
    out: dict = {"tables": {}, "keys": {}, "joins": {}, "ranges": {}, "panel": {}, "structure": {}}

    pks = {"country": "country_id", "date": "date_id", "health_system": "system_id",
           "performance": "perf_id", "workforce": "workforce_id"}
    for k, df in t.items():
        out["tables"][k] = {"rows": len(df), "cols": df.shape[1], "nulls": int(df.isna().sum().sum()),
                            "dup_rows": int(df.duplicated().sum())}
        out["keys"][k] = {"pk": pks[k], "unique": bool(df[pks[k]].is_unique)}

    # natural keys
    out["keys"]["perf_natural_unique"] = bool(~t["performance"].duplicated(["system_id", "date_id"]).any())
    out["keys"]["wf_natural_unique"] = bool(~t["workforce"].duplicated(["system_id", "survey_year"]).any())

    # FK integrity / orphans
    for fact in ["performance", "workforce"]:
        f = t[fact]
        out["joins"][fact] = {
            "orphan_system": int((~f.system_id.isin(t["health_system"].system_id)).sum()),
            "orphan_country": int((~f.country_id.isin(t["country"].country_id)).sum()),
            "orphan_date": int((~f.date_id.isin(t["date"].date_id)).sum()),
        }
        chk = f.merge(t["health_system"][["system_id", "country_id"]], on="system_id", suffixes=("", "_hs"))
        out["joins"][fact]["country_mismatch_vs_health_system"] = int((chk.country_id != chk.country_id_hs).sum())
    wf = t["workforce"].merge(t["date"][["date_id", "year", "quarter"]], on="date_id")
    out["joins"]["workforce"]["date_not_q4_of_survey_year"] = int(((wf.quarter != 4) | (wf.year != wf.survey_year)).sum())

    # panel completeness
    p = t["performance"]
    out["panel"]["perf_quarters_per_system"] = p.groupby("system_id").size().describe().to_dict()
    out["panel"]["wf_years"] = sorted(t["workforce"].survey_year.unique().tolist())
    out["panel"]["wf_years_per_system"] = t["workforce"].groupby("system_id").size().describe().to_dict()
    hs = t["health_system"]
    out["panel"]["regions_per_country"] = hs.groupby("country_id").size().value_counts().to_dict()
    pop_chk = hs.groupby("country_id").population_thousands.sum().div(1000).rename("sum_regions_m").to_frame().join(
        t["country"].set_index("country_id").population_millions)
    out["panel"]["region_pop_sum_vs_country_max_abs_diff_m"] = float((pop_chk.sum_regions_m - pop_chk.population_millions).abs().max())

    # ranges
    pp, ww = performance_panel(), workforce_panel()
    for m in PERF_METRICS + WF_METRICS:
        s = (pp if m in PERF_METRICS else ww)[m]
        lo, hi = PLAUSIBLE[m]
        out["ranges"][m] = {"min": float(s.min()), "p01": float(s.quantile(.01)), "median": float(s.median()),
                            "p99": float(s.quantile(.99)), "max": float(s.max()), "nulls": int(s.isna().sum()),
                            "impossible": int(((s < lo) | (s > hi)).sum())}

    # structure: variance decomposition (how much of each metric is country vs region vs time)
    dec = {}
    for m in PERF_METRICS:
        s = pp[m]
        tot = s.var()
        country_mean = pp.groupby("country_id")[m].transform("mean")
        region_mean = pp.groupby("system_id")[m].transform("mean")
        dec[m] = {"share_between_country": float(country_mean.var() / tot),
                  "share_region_within_country": float((region_mean - country_mean).var() / tot),
                  "share_within_region_over_time": float((s - region_mean).var() / tot)}
    out["structure"]["variance_decomposition_perf"] = dec
    decw = {}
    for m in WF_METRICS:
        s = ww[m]; tot = s.var()
        cm = ww.groupby("country_id")[m].transform("mean"); rm = ww.groupby("system_id")[m].transform("mean")
        decw[m] = {"share_between_country": float(cm.var() / tot),
                   "share_region_within_country": float((rm - cm).var() / tot),
                   "share_within_region_over_time": float((s - rm).var() / tot)}
    out["structure"]["variance_decomposition_wf"] = decw

    # area_type gradient check (dictionary says none by design)
    at = pp.groupby("area_type")[["icu_occupancy_pct", "elective_wait_weeks", "ed_4hr_pct", "avg_length_of_stay_days"]].mean()
    out["structure"]["area_type_means"] = at.round(2).to_dict()

    # seasonality check (dictionary says none by design)
    pre = pp[pp.pandemic_phase == "Pre-Pandemic"]
    out["structure"]["pre_pandemic_quarter_means_icu"] = pre.groupby("quarter").icu_occupancy_pct.mean().round(2).to_dict()

    # constant-within-region columns (static by construction?)
    const = {}
    for m in PERF_METRICS:
        const[m] = float((pp.groupby("system_id")[m].nunique() == 1).mean())
    out["structure"]["share_regions_constant_over_time"] = const

    # decimals: values with more decimals than dictionary says (rounding artefacts)
    corr = pp[PERF_METRICS].corr().round(2)
    out["structure"]["top_abs_correlations_perf"] = (
        corr.where(np.triu(np.ones(corr.shape, dtype=bool), 1)).stack().abs().sort_values(ascending=False).head(12)
        .rename_axis(["a", "b"]).reset_index(name="r").to_dict("records"))
    return out


def main():
    res = run()
    ARTIFACTS.mkdir(exist_ok=True)
    (ARTIFACTS / "forensics.json").write_text(json.dumps(res, indent=2, default=str))
    print(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    main()
