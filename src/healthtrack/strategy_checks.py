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


def _nested_components(df, col):
    """Nested random-effects variance components by ANOVA moments: country / region-within-country / quarter noise.
    Quarters per region are balanced (k); regions per country unbalanced (4, 8, 12).
    E[MS_e] = s2e; E[MS_r] = s2e + k s2r; E[MS_c] = s2e + k s2r + k2 s2c, k2 = (N - sum N_c^2 / N)/(C - 1).
    (The coefficient on s2r in E[MS_c] reduces to k when quarters are balanced.)"""
    y = df[col].to_numpy(); c = df.country_id.to_numpy(); r = df.system_id.to_numpy()
    k = df.groupby("system_id").size().iloc[0]
    N = len(y); gm = y.mean()
    rm = df.groupby("system_id")[col].transform("mean").to_numpy()
    cm = df.groupby("country_id")[col].transform("mean").to_numpy()
    R = df.system_id.nunique(); C = df.country_id.nunique()
    ms_e = ((y - rm) ** 2).sum() / (N - R)
    ms_r = ((rm - cm) ** 2).sum() / (R - C)
    ms_c = ((cm - gm) ** 2).sum() / (C - 1)
    Nc = df.groupby("country_id").size().to_numpy()
    k2 = (N - (Nc ** 2).sum() / N) / (C - 1)
    s2e = ms_e
    s2r = max((ms_r - ms_e) / k, 0.0)
    s2c = max((ms_c - ms_r) / k2, 0.0)
    return s2c, s2r, s2e


def variance_components(pp, b=500):
    """Critic round 2, #1-#3: one method for LEVELS (2024) and GAPS (2024 minus own 2018-19 baseline), all metrics.
    For gaps, the region's baseline-mean noise (s2e_base / 8) sits in the region component and is subtracted.
    Shares are of signal (country + region); 'regional share' = s2r / (s2c + s2r). CIs: country bootstrap."""
    metrics = {"ed_4hr_pct": False, "elective_wait_weeks": True, "icu_occupancy_pct": False,
               "readmission_30d_pct": False, "avg_length_of_stay_days": True}
    late = pp[pp.year == 2024].copy(); base = pp[pp.year.isin([2018, 2019])].copy()
    out = {}
    for m, logit in metrics.items():
        f = np.log if logit else (lambda s: s)
        L = late[["country_id", "system_id"]].assign(v=f(late[m]))
        Bq = base[["country_id", "system_id"]].assign(v=f(base[m]))
        bmean = Bq.groupby("system_id").v.mean()
        G = L.assign(v=L.v - L.system_id.map(bmean))
        s2e_base = ((Bq.v - Bq.groupby("system_id").v.transform("mean")) ** 2).sum() / (len(Bq) - Bq.system_id.nunique())

        def shares(Ld, Gd, s2eb):
            c1, r1, e1 = _nested_components(Ld, "v")
            c2, r2, e2 = _nested_components(Gd, "v")
            r2 = max(r2 - s2eb / 8, 0.0)
            lv = r1 / (c1 + r1) if c1 + r1 > 0 else np.nan
            gp = r2 / (c2 + r2) if c2 + r2 > 0 else np.nan
            return lv, gp, (c1, r1, e1), (c2, r2, e2)

        lv, gp, lc, gc = shares(L, G, s2e_base)
        ids = L.country_id.unique()
        Lg = {i: L[L.country_id == i] for i in ids}; Gg = {i: G[G.country_id == i] for i in ids}
        bl, bg = [], []
        for _ in range(b):
            s = RNG.choice(ids, len(ids))
            # relabel resampled countries/regions so duplicates are distinct clusters
            Ls = pd.concat([Lg[c].assign(country_id=j, system_id=Lg[c].system_id * 1000 + j) for j, c in enumerate(s)])
            Gs = pd.concat([Gg[c].assign(country_id=j, system_id=Gg[c].system_id * 1000 + j) for j, c in enumerate(s)])
            a, g2, _, _ = shares(Ls, Gs, s2e_base)
            bl.append(a); bg.append(g2)
        q = lambda v: [round(float(np.nanpercentile(v, 2.5)), 3), round(float(np.nanpercentile(v, 97.5)), 3)]
        out[m] = {"scale": "log" if logit else "raw",
                  "level_2024": {"sd_country": round(float(np.sqrt(lc[0])), 4), "sd_region_within": round(float(np.sqrt(lc[1])), 4),
                                 "sd_quarter_noise": round(float(np.sqrt(lc[2])), 4), "regional_share": round(float(lv), 3), "ci95": q(bl)},
                  "gap_vs_2018_19": {"sd_country": round(float(np.sqrt(gc[0])), 4), "sd_region_within": round(float(np.sqrt(gc[1])), 4),
                                     "regional_share": round(float(gp), 3) if not np.isnan(gp) else None, "ci95": q(bg)}}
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
            "slope_per_1sd_LOS": round(m.params.iloc[1] * rr.avg_length_of_stay_days_w.std(), 3),
            "ci95_per_1sd_LOS": [round(lo * rr.avg_length_of_stay_days_w.std(), 3), round(hi * rr.avg_length_of_stay_days_w.std(), 3)],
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
            "verdict": "Not supported between countries (n=32, wide CIs): no association in the hypothesised direction; the burnout association has the opposite sign and is unexplained. The within-country test has no power (ED gap is national) and is not counted as evidence."}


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


def fdr_all(res):
    """BH-FDR over the 26 discovery p-values plus every p-value produced in this module."""
    d = json.loads((ARTIFACTS / "discovery_probes.json").read_text())
    ps = []
    def walk(x, path):
        if isinstance(x, dict):
            if isinstance(x.get("p"), (int, float)):
                ps.append((path, x["p"]))
            for k, v in x.items():
                walk(v, f"{path}/{k}")
        elif isinstance(x, list) and len(x) == 2 and all(isinstance(v, (int, float)) for v in x) and "ols" in path:
            ps.append((path, x[1]))
    walk(d, "discovery")
    walk({k: res[k] for k in ["los_readmission", "workforce_between", "spend_recovery", "shock_gap_additive"]}, "checks")
    rej, q, _, _ = multipletests([p for _, p in ps], method="fdr_bh")
    return {"n_tests": len(ps), "survive_fdr_0.05": [(n, round(p, 4), round(qq, 4)) for (n, p), qq, rj in zip(ps, q, rej) if rj]}


def flagship_robustness(pp) -> dict:
    """Regional share of 2024-style LEVEL variance for 2022, 2023, 2024 (point estimates), and the effect of
    population weighting isolated on raw (not noise-corrected) within-country shares (critic M12 #15)."""
    out = {}
    for yr in [2022, 2023, 2024]:
        L = pp[pp.year == yr]
        row = {}
        for m, lg in [("ed_4hr_pct", 0), ("elective_wait_weeks", 1), ("icu_occupancy_pct", 0), ("readmission_30d_pct", 0), ("avg_length_of_stay_days", 1)]:
            d = L[["country_id", "system_id"]].assign(v=np.log(L[m]) if lg else L[m])
            c, r, e = _nested_components(d, "v")
            row[m] = round(r / (c + r), 3)
        out[str(yr)] = row
    L = pp[pp.year == 2024]
    rm = L.groupby(["country_id", "system_id"]).agg(ed=("ed_4hr_pct", "mean"), readm=("readmission_30d_pct", "mean"),
                                                    waits=("elective_wait_weeks", "mean"), icu=("icu_occupancy_pct", "mean"),
                                                    los=("avg_length_of_stay_days", "mean"), w=("population_thousands", "first")).reset_index()
    iso = {}
    for m in ["ed", "readm", "waits", "icu", "los"]:
        x = np.log(rm[m]) if m in ("waits", "los") else rm[m]
        for lab, w in [("unweighted", np.ones(len(rm))), ("population_weighted", rm.w.to_numpy())]:
            gm = np.average(x, weights=w)
            cm = pd.Series(x).groupby(rm.country_id).transform(lambda s_: np.average(s_, weights=w[s_.index]))
            iso.setdefault(m, {})[lab] = round(float(np.average((x - cm) ** 2, weights=w) / np.average((x - gm) ** 2, weights=w)), 3)
    out["raw_within_share_2024_weighting_isolated"] = iso
    # placebo: shuffle regions across countries (keeping country sizes); a method that only restated the labels
    # would still find national structure. Expect the regional share to jump towards 1 for every gauge.
    rng = np.random.default_rng(3)
    regions = L.drop_duplicates("system_id")[["system_id", "country_id"]]
    plac = {}
    for m, lg in [("ed_4hr_pct", 0), ("readmission_30d_pct", 0), ("avg_length_of_stay_days", 1)]:
        vals = []
        for _ in range(50):
            perm = dict(zip(regions.system_id, rng.permutation(regions.country_id.to_numpy())))
            d = L[["system_id"]].assign(country_id=L.system_id.map(perm), v=np.log(L[m]) if lg else L[m])
            c, r, e = _nested_components(d, "v")
            vals.append(r / (c + r) if c + r > 0 else np.nan)
        plac[m] = {"placebo_regional_share_mean": round(float(np.nanmean(vals)), 3), "placebo_min": round(float(np.nanmin(vals)), 3)}
    out["placebo_shuffled_countries_2024"] = plac
    return out


def run():
    pp, ww = performance_panel(), workforce_panel()
    r = region_table(pp, ww)
    res = {"gauges": gauges(r), "layers_gap_only_superseded": layers(r, pp), "variance_components": variance_components(pp),
           "los_readmission": los_readmission_ci(pp), "workforce_between": workforce_between(r, pp, ww),
           "spend_recovery": spend_recovery(r, pp), "shock_gap_additive": shock_gap_additive(r)}
    res["fdr_all"] = fdr_all(res)
    return res


def main():
    res = run()
    (ARTIFACTS / "strategy_checks.json").write_text(json.dumps(res, indent=2, default=str))
    # artifacts that reports and the app read directly (previously produced ad hoc; now part of the pipeline)
    (ARTIFACTS / "variance_components.json").write_text(json.dumps(res["variance_components"], indent=1, default=str))
    (ARTIFACTS / "flagship_robustness.json").write_text(json.dumps(flagship_robustness(performance_panel()), indent=1, default=str))
    print(json.dumps({k: res[k] for k in ["los_readmission", "workforce_between", "fdr_all"]}, indent=1, default=str))


if __name__ == "__main__":
    main()
