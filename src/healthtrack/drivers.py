"""Mission 6 (+ brief's optional drivers model): what is associated with strain, recovery and efficiency.
Associations only (brief RULE). Circularity guards: a variable that is a component of an outcome is never used to
explain it; recovery is explained only by pre-period (2018-19) variables. Standardised coefficients (per 1 SD),
country-clustered CIs; between-country (n=32 country means) and within-country (region minus country mean) shown
separately; BH-FDR across all driver tests. Optional GBM vs linear compared on grouped (by country) CV."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import GroupKFold, cross_val_predict
from statsmodels.stats.multitest import multipletests

from .config import ARTIFACTS, PROCESSED


def build_frame():
    s = pd.read_parquet(PROCESSED / "region_scores.parquet").set_index("system_id")
    reg = pd.read_parquet(PROCESSED / "regions.parquet").set_index("system_id")
    wf = pd.read_parquet(PROCESSED / "workforce.parquet")
    late_wf = wf[wf.survey_year.isin([2023, 2024])].groupby("system_id")[["burnout_index", "vacancy_rate_pct", "doctors_per_1000", "nurses_per_1000"]].mean()
    d = pd.DataFrame(index=s.index)
    d["country_id"] = s.country_id
    d["strain"] = s.strain
    d["income_group"] = s.income_group
    # strain WITHOUT the vacancy component (circularity guard for workforce drivers; critic M12 #14)
    zc = ["z_icu_occupancy", "z_ed_shortfall", "z_elective_wait", "z_bed_supply"]
    d["strain_novac"] = s[zc].mean(axis=1)
    d["lost_ground_recovered"] = s.throughput_lost_ground_recovered
    d["efficiency_resid"] = s.resid_spend
    # candidate drivers
    d["log_spend_2024"] = np.log(reg.latest_health_spend_per_capita_usd)
    d["log_spend_base"] = np.log(reg.base_health_spend_per_capita_usd)
    d["burnout_2024"] = reg.latest_burnout_index
    d["burnout_base"] = reg.base_burnout_index
    d["vacancy_base"] = reg.base_vacancy_rate_pct
    d["burnout_rise_to_peak"] = reg.peak_burnout_index - reg.base_burnout_index
    d["los_2024"] = reg.latest_avg_length_of_stay_days
    d["los_base"] = reg.base_avg_length_of_stay_days
    d["staff_base"] = reg.base_doctors_per_1000 + reg.base_nurses_per_1000
    d["staff_2024"] = reg.latest_doctors_per_1000 + reg.latest_nurses_per_1000
    d["beds_base"] = np.log(reg.base_beds_per_1000)
    d["base_wait"] = np.log(reg.base_elective_wait_weeks)
    d["vacancy_2324"] = late_wf.vacancy_rate_pct
    d["burnout_2324"] = late_wf.burnout_index
    d["beds_2324"] = np.log(reg.latest_beds_per_1000)
    return d


SPECS = {  # outcome: drivers (components of the outcome excluded)
    "strain": ["log_spend_2024", "los_2024", "staff_2024"],                             # strain contains ICU, ED, waits, beds, vacancy
    "strain_novac": ["burnout_2024"],                                                   # burnout correlates with vacancy (r=0.58): test vs vacancy-free strain
    "lost_ground_recovered": ["log_spend_base", "vacancy_base", "burnout_base", "burnout_rise_to_peak", "los_base", "staff_base", "beds_base", "base_wait"],
    "efficiency_resid": ["vacancy_2324", "burnout_2324", "beds_2324", "staff_2024"],      # outcome contains waits, readmission, LOS, spend
}


def _z(s):
    return (s - s.mean()) / s.std()


def associations(d):
    rows = []
    for y, xs in SPECS.items():  # between-country terms are adjusted for income group (4 groups, n = 32)
        for x in xs:
            dd = d[[y, x, "country_id"]].dropna()
            # within country: demean both by country
            w = dd[[y, x]] - dd.groupby("country_id")[[y, x]].transform("mean")
            w = w.assign(country_id=dd.country_id)
            w[[y, x]] = w[[y, x]].apply(_z)
            mw = smf.ols(f"{y} ~ {x}", w).fit(cov_type="cluster", cov_kwds={"groups": w.country_id})
            c = dd.groupby("country_id")[[y, x]].mean().apply(_z)
            c["income_group"] = d.groupby("country_id").income_group.first()
            mb = smf.ols(f"{y} ~ {x} + C(income_group)", c).fit(cov_type="HC3")
            for level, m in [("within_country", mw), ("between_country", mb)]:
                lo, hi = m.conf_int().loc[x]
                rows.append({"outcome": y, "driver": x, "level": level, "std_coef": round(m.params[x], 3),
                             "ci95_lo": round(lo, 3), "ci95_hi": round(hi, 3), "p": m.pvalues[x], "n": int(m.nobs)})
    dd = d[["strain", "burnout_2024", "country_id"]]
    w = dd[["strain", "burnout_2024"]] - dd.groupby("country_id")[["strain", "burnout_2024"]].transform("mean")
    w = w.apply(_z).assign(country_id=dd.country_id)
    mu = smf.ols("strain ~ burnout_2024", w).fit(cov_type="cluster", cov_kwds={"groups": w.country_id})
    lo, hi = mu.conf_int().loc["burnout_2024"]
    rows.append({"outcome": "strain (incl. vacancy) [circularity demo, not a driver]", "driver": "burnout_2024", "level": "within_country",
                 "std_coef": round(mu.params["burnout_2024"], 3), "ci95_lo": round(lo, 3), "ci95_hi": round(hi, 3), "p": mu.pvalues["burnout_2024"], "n": int(mu.nobs)})
    t = pd.DataFrame(rows)
    test = ~t.outcome.str.contains("circularity demo")
    rej, q, _, _ = multipletests(t.p[test], method="fdr_bh")
    t.loc[test, "q_fdr"] = q.round(4); t.loc[test, "survives_fdr"] = rej
    t["survives_fdr"] = t.survives_fdr.fillna(False).astype(bool); t["p"] = t.p.round(4)
    return t


def complexity_dividend(d):
    """Brief s7 optional drivers model: GBM vs linear vs mean baseline, grouped CV by country (6 folds).
    Out-of-fold R^2; report GBM only if it beats linear by a margin larger than the fold-to-fold spread."""
    out = {}
    for y, xs in SPECS.items():
        if len(xs) < 2:
            continue
        dd = d[[y] + xs + ["country_id"]].dropna()
        X, Y, g = dd[xs].values, dd[y].values, dd.country_id.values
        cv = GroupKFold(n_splits=6)
        res = {}
        for name, est in [("linear", LinearRegression()), ("gbm", GradientBoostingRegressor(n_estimators=200, max_depth=2, learning_rate=0.05, subsample=0.8, random_state=0))]:
            pred = cross_val_predict(est, X, Y, cv=cv, groups=g)
            fold_r2 = []
            for tr, te in cv.split(X, Y, g):
                ss = ((Y[te] - Y[te].mean()) ** 2).sum()
                fold_r2.append(1 - ((Y[te] - pred[te]) ** 2).sum() / ss)
            res[name] = {"oof_r2": round(float(1 - ((Y - pred) ** 2).sum() / ((Y - Y.mean()) ** 2).sum()), 3),
                         "fold_r2_mean": round(float(np.mean(fold_r2)), 3), "fold_r2_sd": round(float(np.std(fold_r2)), 3)}
        res["gbm_minus_linear_oof_r2"] = round(res["gbm"]["oof_r2"] - res["linear"]["oof_r2"], 3)
        res["gbm_adds_value"] = bool(res["gbm_minus_linear_oof_r2"] > max(res["gbm"]["fold_r2_sd"], res["linear"]["fold_r2_sd"]))
        out[y] = res
    return out


def run():
    d = build_frame()
    t = associations(d)
    cd = complexity_dividend(d)
    t.to_csv(ARTIFACTS / "drivers_associations.csv", index=False)
    res = {"associations_surviving_fdr": t[t.survives_fdr].to_dict("records"), "n_tests": int((~t.outcome.str.contains("circularity demo")).sum()),
           "n_tests_note": "excludes the circularity demonstration row (not a test of a driver)",
           "complexity_dividend": cd}
    (ARTIFACTS / "drivers_summary.json").write_text(json.dumps(res, indent=2, default=str))
    return t, res


def main():
    t, res = run()
    print(t.to_string())
    print(json.dumps(res["complexity_dividend"], indent=1))


if __name__ == "__main__":
    main()
