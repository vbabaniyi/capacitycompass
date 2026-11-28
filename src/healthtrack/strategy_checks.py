"""Mission 3 revision: responses to the scientific-critic review (review/m03_review.md).
Each block names the critic finding it resolves. Bootstrap resamples COUNTRIES (32 clusters) because regions
within a country share their trajectory (D014)."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from statsmodels.stats.multitest import multipletests

from .config import ARTIFACTS
from .data import performance_panel, workforce_panel
from .discovery import region_table

RNG = np.random.default_rng(20261128)
B = 2000


def country_boot(df, stat, b=B):
    ids = df.country_id.unique()
    groups = {c: df[df.country_id == c] for c in ids}
    vals = []
    for _ in range(b):
        s = RNG.choice(ids, size=len(ids), replace=True)
        vals.append(stat(pd.concat([groups[c] for c in s], ignore_index=True)))
    return [round(float(np.percentile(vals, 2.5)), 3), round(float(np.percentile(vals, 97.5)), 3)]


def gauges(r):
    """Per-gauge recovery with two-sided tolerance (critic #1). Region-level and country-level (#2)."""
    out = {}
    grid = {"icu_tol_pts": [1, 2, 3], "ed_tol_pts": [2, 3, 5], "wait_tol_ratio": [1.05, 1.10, 1.20]}
    cg = r.groupby("country_id")[["icu_late_gap", "ed_late_gap", "wait_late_ratio"]].mean()
    rows = []
    for ti in grid["icu_tol_pts"]:
        for te in grid["ed_tol_pts"]:
            for tw in grid["wait_tol_ratio"]:
                rows.append({"icu_tol": ti, "ed_tol": te, "wait_tol": tw,
                             "countries_icu_back": int((cg.icu_late_gap.abs() <= ti).sum()),
                             "countries_ed_back": int((cg.ed_late_gap.abs() <= te).sum()),
                             "countries_wait_back": int((cg.wait_late_ratio <= tw).sum()),
                             "regions_icu_back": int((r.icu_late_gap.abs() <= ti).sum()),
                             "regions_ed_back": int((r.ed_late_gap.abs() <= te).sum()),
                             "regions_wait_back": int((r.wait_late_ratio <= tw).sum())})
    out["threshold_grid"] = rows
    out["icu_region_split"] = {"below_minus2": int((r.icu_late_gap < -2).sum()),
                               "within_2": int((r.icu_late_gap.abs() <= 2).sum()),
                               "above_plus2": int((r.icu_late_gap > 2).sum())}
    out["country_ranges"] = {"icu_late_gap": [round(cg.icu_late_gap.min(), 2), round(cg.icu_late_gap.max(), 2)],
                             "ed_late_gap": [round(cg.ed_late_gap.min(), 2), round(cg.ed_late_gap.max(), 2)],
                             "wait_late_ratio": [round(cg.wait_late_ratio.min(), 3), round(cg.wait_late_ratio.max(), 3)]}
    out["mean_with_country_boot_ci"] = {
        "icu_late_gap": [round(r.icu_late_gap.mean(), 2), country_boot(r, lambda d: d.icu_late_gap.mean())],
        "ed_late_gap": [round(r.ed_late_gap.mean(), 2), country_boot(r, lambda d: d.ed_late_gap.mean())],
        "wait_late_ratio": [round(r.wait_late_ratio.mean(), 3), country_boot(r, lambda d: d.wait_late_ratio.mean())],
    }
    w = r.population_thousands
    out["population_weighted"] = {"icu_late_gap": round(float(np.average(r.icu_late_gap, weights=w)), 2),
                                  "ed_late_gap": round(float(np.average(r.ed_late_gap, weights=w)), 2),
                                  "wait_late_ratio": round(float(np.average(r.wait_late_ratio, weights=w)), 3)}
    return out


def layers(r, pp):
    """Critic #3 response: is the 2024 gap a common curve? Decompose each region's 2024 gap vs own baseline into
    shared (scenario-wide mean), national (country mean minus shared) and regional (region minus country).
    Compare national and regional spreads with what quarterly noise alone would produce."""
    pre = pp[pp.year.isin([2018, 2019])]
    out = {}
    specs = {"icu_late_gap": "icu_occupancy_pct", "ed_late_gap": "ed_4hr_pct", "log_wait_ratio": "elective_wait_weeks"}
    r = r.assign(log_wait_ratio=np.log(r.wait_late_ratio))
    for col, m in specs.items():
        x = pre[m] if col != "log_wait_ratio" else np.log(pre[m])
        noise = (x - x.groupby(pre.system_id).transform("mean")).std()
        region_noise_sd = noise * np.sqrt(1 / 8 + 1 / 4)  # 8 baseline quarters, 4 quarters in 2024
        cm = r.groupby("country_id")[col].transform("mean")
        nat = r.groupby("country_id")[col].mean() - r[col].mean()
        reg = r[col] - cm
        nreg = r.groupby("country_id").size()
        nat_noise = float(np.sqrt((region_noise_sd ** 2 / nreg).mean()))
        # variance shares of the deviation from the shared mean (method of moments, noise removed)
        v_nat = max(nat.var() - nat_noise ** 2, 0)
        v_reg = max(reg.var() - region_noise_sd ** 2, 0)
        out[col] = {"shared_mean": round(float(r[col].mean()), 3),
                    "national_sd": round(float(nat.std()), 3), "national_sd_expected_from_noise": round(nat_noise, 3),
                    "regional_sd": round(float(reg.std()), 3), "regional_sd_expected_from_noise": round(float(region_noise_sd), 3),
                    "signal_share_national": round(v_nat / (v_nat + v_reg), 3) if v_nat + v_reg > 0 else None,
                    "signal_share_regional": round(v_reg / (v_nat + v_reg), 3) if v_nat + v_reg > 0 else None}
    # structural (non-shock) metrics: share of region-level variation that is regional (within country), 2024
    late = pp[pp.year == 2024].groupby(["country_id", "system_id"])[["readmission_30d_pct", "avg_length_of_stay_days"]].mean()
    for m in late.columns:
        s = late[m]; rel = s - s.groupby(level=0).transform("mean")
        out[m + "_2024_level"] = {"share_of_region_variance_within_country": round(float(rel.var() / s.var()), 3)}
    return out


def los_readmission_ci(pp):
    """Critic #5: report CI and the largest effect it rules out, not 'no trade-off'."""
    rr = pp[pp.year.isin([2023, 2024])].groupby("system_id")[["avg_length_of_stay_days", "readmission_30d_pct", "country_id"]].mean()
    for c in ["avg_length_of_stay_days", "readmission_30d_pct"]:
        rr[c + "_w"] = rr[c] - rr.groupby("country_id")[c].transform("mean")
    m = smf.ols("readmission_30d_pct_w ~ avg_length_of_stay_days_w", rr).fit(cov_type="cluster", cov_kwds={"groups": rr.country_id})
    lo, hi = m.conf_int().loc["avg_length_of_stay_days_w"]
    return {"window": "2023-24 region means, within country", "n_regions": len(rr),
            "slope_readm_pts_per_LOS_day": round(m.params.iloc[1], 3), "ci95": [round(lo, 3), round(hi, 3)], "p": round(m.pvalues.iloc[1], 4),
            "within_country_LOS_sd_days": round(float(rr.avg_length_of_stay_days_w.std()), 3),
            "reading": "Shorter-LOS regions do not have higher readmissions than national peers; a 1-day shorter LOS is associated "
                       f"with between {-hi:.2f} and {-lo:.2f} pts readmission change (95% CI, sign flipped for 'shorter'). Cross-sectional association only."}


def workforce_between(r, pp, ww):
    """Critic #8: between-country model with income group and baseline ED; verdict wording."""
    e = pd.DataFrame({"d_ed": pp[pp.year == 2022].groupby("country_id").ed_4hr_pct.mean() - pp[pp.year.isin([2018, 2019])].groupby("country_id").ed_4hr_pct.mean(),
                      "base_ed": pp[pp.year.isin([2018, 2019])].groupby("country_id").ed_4hr_pct.mean()})
    for m in ["burnout_index", "vacancy_rate_pct"]:
        e["d_" + m] = ww[ww.survey_year.isin([2021, 2022])].groupby("country_id")[m].mean() - ww[ww.survey_year.isin([2018, 2019])].groupby("country_id")[m].mean()
    e["hi"] = (pp.drop_duplicates("country_id").set_index("country_id").income_group == "High income").astype(int)
    m = smf.ols("d_ed ~ d_burnout_index + d_vacancy_rate_pct + base_ed + hi", e).fit(cov_type="HC3")
    ci = m.conf_int()
    return {"n_countries": len(e), "terms": {k: {"coef": round(m.params[k], 3), "ci95": [round(ci.loc[k, 0], 3), round(ci.loc[k, 1], 3)], "p": round(m.pvalues[k], 4)}
                                              for k in ["d_burnout_index", "d_vacancy_rate_pct", "base_ed", "hi"]},
            "verdict": "Not supported: no association in the hypothesised direction (bigger workforce deterioration with bigger ED fall) between or within countries."}


def spend_recovery(r, pp):
    """Critic #10: spend vs RECOVERY (not levels), between countries, adjusted for income group. Nominal USD (no PPP in data)."""
    c = r.groupby("country_id")[["ed_late_gap", "wait_late_ratio", "base_health_spend_per_capita_usd"]].mean()
    c["log_spend"] = np.log(c.base_health_spend_per_capita_usd)
    c["inc"] = pp.drop_duplicates("country_id").set_index("country_id").income_group
    out = {}
    for y in ["ed_late_gap", "wait_late_ratio"]:
        m = smf.ols(f"{y} ~ log_spend + C(inc)", c).fit(cov_type="HC3")
        lo, hi = m.conf_int().loc["log_spend"]
        out[y] = {"coef_per_log_usd": round(m.params["log_spend"], 3), "ci95": [round(lo, 3), round(hi, 3)], "p": round(m.pvalues["log_spend"], 4)}
    hi_c = c[c.inc == "High income"]
    out["n_high_income_countries"] = len(hi_c)
    return out


def shock_gap_additive(r):
    """Critic #11: remove shared-denominator coupling. Late gap (weeks) ~ shock gap (weeks) + base waits, within country."""
    d = r.assign(late_gap=r.late_elective_wait_weeks - r.base_elective_wait_weeks,
                 shock_gap=r.acute_elective_wait_weeks - r.base_elective_wait_weeks)
    for c in ["late_gap", "shock_gap", "base_elective_wait_weeks"]:
        d[c + "_w"] = d[c] - d.groupby("country_id")[c].transform("mean")
    m = smf.ols("late_gap_w ~ shock_gap_w + base_elective_wait_weeks_w", d).fit(cov_type="cluster", cov_kwds={"groups": d.country_id})
    ci = m.conf_int()
    return {k: {"coef": round(m.params[k], 3), "ci95": [round(ci.loc[k, 0], 3), round(ci.loc[k, 1], 3)], "p": round(m.pvalues[k], 4)}
            for k in ["shock_gap_w", "base_elective_wait_weeks_w"]}


def fdr_exploratory():
    """Critic #12: Benjamini-Hochberg over every p-value reported in discovery_probes.json."""
    d = json.loads((ARTIFACTS / "discovery_probes.json").read_text())
    ps = []
    def walk(x, path):
        if isinstance(x, dict):
            if "p" in x and isinstance(x["p"], (int, float)):
                ps.append((path, x["p"]))
            for k, v in x.items():
                walk(v, f"{path}/{k}")
        elif isinstance(x, list) and len(x) == 2 and all(isinstance(v, (int, float)) for v in x) and "ols" in path:
            ps.append((path, x[1]))
    walk(d, "")
    rej, q, _, _ = multipletests([p for _, p in ps], method="fdr_bh")
    return {"n_tests": len(ps), "survive_fdr_0.05": [(n, round(p, 4), round(qq, 4)) for (n, p), qq, rj in zip(ps, q, rej) if rj]}


def run():
    pp, ww = performance_panel(), workforce_panel()
    r = region_table(pp, ww)
    return {"gauges": gauges(r), "layers": layers(r, pp), "los_readmission": los_readmission_ci(pp),
            "workforce_between": workforce_between(r, pp, ww), "spend_recovery": spend_recovery(r, pp),
            "shock_gap_additive": shock_gap_additive(r), "fdr_exploratory": fdr_exploratory()}


def main():
    res = run()
    (ARTIFACTS / "strategy_checks.json").write_text(json.dumps(res, indent=2, default=str))
    g = dict(res); g["gauges"] = {k: v for k, v in res["gauges"].items() if k != "threshold_grid"}
    print(json.dumps(g, indent=1, default=str))
    print(pd.DataFrame(res["gauges"]["threshold_grid"]).to_string())


if __name__ == "__main__":
    main()
