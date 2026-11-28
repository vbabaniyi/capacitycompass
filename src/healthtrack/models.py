"""Mission 11: the three board models (brief section 7). Each is transparent, saved as JSON parameters, and
re-runnable on any region x quarter panel with the same columns (scalability criterion).

Q1 StrainIndex      : weighted mean of standardised 2024 components; weight-robustness by Dirichlet draws.
Q2 classify_recovery: per-gauge label vs own 2018-19 baseline, thresholds tied to measured noise.
Q3 efficiency       : free-disposal-hull (FDH) frontier + regression residual, outcomes vs spend and staff.
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

from .config import ARTIFACTS, PROCESSED

MODELS = ARTIFACTS / "models"
RNG = np.random.default_rng(20261128)
BASE_YEARS, LATEST = (2018, 2019), 2024


# ----------------------------------------------------------------------------------------------- Q1 strain
# component: (source column, transform, direction) direction +1 = higher means more strain
STRAIN_COMPONENTS = {
    "icu_occupancy": ("icu_occupancy_pct", "raw", +1),
    "ed_shortfall": ("ed_4hr_pct", "raw", -1),          # lower ED 4-hr = more strain
    "elective_wait": ("elective_wait_weeks", "log", +1),
    "bed_supply": ("beds_per_1000", "log", -1),         # fewer beds = more strain
    "vacancy": ("vacancy_rate_pct", "raw", +1),
}


def region_year_inputs(panel: pd.DataFrame, wf: pd.DataFrame, year: int) -> pd.DataFrame:
    p = panel[panel.year == year].groupby("system_id")[["icu_occupancy_pct", "ed_4hr_pct", "elective_wait_weeks", "beds_per_1000"]].mean()
    w = wf[wf.survey_year == year].set_index("system_id")[["vacancy_rate_pct"]]
    dims = panel.drop_duplicates("system_id").set_index("system_id")[["system_code", "country_id", "country_name", "income_group", "population_thousands"]]
    return dims.join(p).join(w)


@dataclass
class StrainIndex:
    weights: dict = field(default_factory=lambda: {k: 0.2 for k in STRAIN_COMPONENTS})
    mean: dict = field(default_factory=dict)
    sd: dict = field(default_factory=dict)
    reference: str = "212 regions, 2024 means (latest four quarters); vacancy from the 2024 survey"

    @staticmethod
    def _signed(df: pd.DataFrame) -> pd.DataFrame:
        out = pd.DataFrame(index=df.index)
        for k, (col, tr, d) in STRAIN_COMPONENTS.items():
            x = np.log(df[col]) if tr == "log" else df[col]
            out[k] = d * x
        return out

    def fit(self, df: pd.DataFrame) -> "StrainIndex":
        s = self._signed(df)
        self.mean, self.sd = s.mean().to_dict(), s.std().to_dict()
        return self

    def components(self, df: pd.DataFrame) -> pd.DataFrame:
        s = self._signed(df)
        return (s - pd.Series(self.mean)) / pd.Series(self.sd)

    def score(self, df: pd.DataFrame, weights: dict | None = None) -> pd.Series:
        w = pd.Series(weights or self.weights)
        return (self.components(df)[w.index] * w).sum(axis=1) / w.sum()

    def save(self, path):
        path.write_text(json.dumps(asdict(self) | {"components": STRAIN_COMPONENTS}, indent=2))


def strain_results(panel, wf):
    x24 = region_year_inputs(panel, wf, LATEST)
    x23 = region_year_inputs(panel, wf, 2023)
    m = StrainIndex().fit(x24)
    comp = m.components(x24)
    idx = m.score(x24)
    out = x24.copy()
    out[[f"z_{c}" for c in comp.columns]] = comp.values
    out["strain"] = idx
    out["strain_rank"] = idx.rank(ascending=False, method="min").astype(int)  # 1 = most strained
    # peer-adjusted: component z minus country mean of that z (what the region owns, flagship)
    peer = comp - comp.groupby(out.country_id).transform("mean")
    out["strain_vs_peers"] = (peer * pd.Series(m.weights)).sum(axis=1) / sum(m.weights.values())
    out["strain_vs_peers_rank_in_country"] = out.groupby("country_id").strain_vs_peers.rank(ascending=False, method="min").astype(int)

    # weight robustness: Dirichlet(1,...,1) = uniform over all weightings
    draws = RNG.dirichlet(np.ones(len(STRAIN_COMPONENTS)), size=2000)
    ranks = np.empty((len(draws), len(out)))
    for i, w in enumerate(draws):
        ranks[i] = (comp.values @ w).argsort()[::-1].argsort() + 1
    out["rank_p05"], out["rank_p50"], out["rank_p95"] = np.percentile(ranks, [5, 50, 95], axis=0).round().astype(int)
    q = len(out) // 4
    out["strain_tier"] = np.where(out.rank_p95 <= q, "High (robust)", np.where(out.rank_p05 > len(out) - q, "Low (robust)",
                         np.where(out.strain_rank <= q, "High (weight-sensitive)", np.where(out.strain_rank > len(out) - q, "Low (weight-sensitive)", "Middle"))))
    top20 = set(out.nsmallest(20, "strain_rank").index)
    in_top20_share = np.array([np.isin(np.argsort(-(comp.values @ w))[:20], [list(out.index).index(i) for i in top20]).mean() for w in draws[:500]])
    from scipy.stats import spearmanr
    rho = [spearmanr(out.strain, comp.values @ w).statistic for w in draws[:500]]
    loo = {}
    for k in m.weights:
        w = {kk: (0 if kk == k else 0.25) for kk in m.weights}
        loo[k] = round(float(spearmanr(out.strain, m.score(x24, w)).statistic), 3)
    # stability over time: same fitted standardisation applied to 2023
    s23 = m.score(x23)
    stab = round(float(spearmanr(out.strain, s23).statistic), 3)
    # how much of the strain index is national (flagship link)
    share_between = float(out.groupby("country_id").strain.transform("mean").var() / out.strain.var())
    m.save(MODELS / "strain_index.json")
    summary = {
        "weights": m.weights, "n": len(out),
        "rank_robustness": {"median_spearman_vs_equal_weights": round(float(np.median(rho)), 3),
                            "p05_spearman": round(float(np.percentile(rho, 5)), 3),
                            "top20_overlap_median": round(float(np.median(in_top20_share)), 3),
                            "top20_overlap_p05": round(float(np.percentile(in_top20_share, 5)), 3),
                            "median_rank_interval_width_90": int(np.median(out.rank_p95 - out.rank_p05))},
        "tiers": out.strain_tier.value_counts().to_dict(),
        "robust_high_regions": out[out.strain_tier == "High (robust)"].system_code.tolist(),
        "leave_one_out_spearman": loo,
        "spearman_2024_vs_2023": stab,
        "share_of_strain_variance_between_countries": round(share_between, 3),
        "component_corr": comp.corr().round(2).to_dict(),
        "top10": out.nsmallest(10, "strain_rank")[["system_code", "strain", "rank_p05", "rank_p95"]].round(3).reset_index().to_dict("records"),
        "top_countries": out.groupby("country_name").strain.mean().nlargest(5).round(3).to_dict(),
        "bottom_countries": out.groupby("country_name").strain.mean().nsmallest(5).round(3).to_dict(),
    }
    return out, summary


# ----------------------------------------------------------------------------------------------- Q2 recovery
RECOVERY_GAUGES = {  # column, transform, direction (+1 = higher is worse)
    "ed": ("ed_4hr_pct", "raw", -1),
    "waits": ("elective_wait_weeks", "log", +1),
    "icu": ("icu_occupancy_pct", "raw", +1),
}
NOISE_K = 2.0       # within NOISE_K x noise SD of baseline counts as recovered
PARTIAL_SHARE = 0.5  # at least half of the acute-phase deterioration undone


def classify_recovery(panel: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    regions = panel.drop_duplicates("system_id").set_index("system_id")[["system_code", "country_id", "country_name", "income_group", "population_thousands"]]
    params = {"noise_k": NOISE_K, "partial_share": PARTIAL_SHARE, "baseline": "2018-19 mean (8 quarters)", "latest": "2024 mean (4 quarters)",
              "deterioration": "worst of Acute and Recovery phase means minus baseline", "gauges": {}}
    for g, (col, tr, d) in RECOVERY_GAUGES.items():
        x = np.log(panel[col]) if tr == "log" else panel[col]
        df = panel[["system_id", "year", "pandemic_phase"]].assign(v=d * x)  # signed: higher = worse
        base = df[df.year.isin(BASE_YEARS)]
        noise = float((base.v - base.groupby("system_id").v.transform("mean")).std())
        gap_noise = noise * np.sqrt(1 / 8 + 1 / 4)
        b = base.groupby("system_id").v.mean()
        late = df[df.year == LATEST].groupby("system_id").v.mean()
        worst = df[df.pandemic_phase.isin(["Acute Pandemic", "Recovery"])].groupby(["system_id", "pandemic_phase"]).v.mean().unstack().max(axis=1)
        gap = late - b
        det = worst - b
        recovered_share = (det - gap) / det.where(det > 0)
        cls = np.where(gap <= NOISE_K * gap_noise, "Recovered",
                       np.where(recovered_share >= PARTIAL_SHARE, "Partial", "Not recovered"))
        regions[f"{g}_gap"] = gap * d if tr == "raw" else np.exp(gap)  # report in natural units (pts, or ratio for waits)
        regions[f"{g}_deterioration"] = det * d if tr == "raw" else np.exp(det)
        regions[f"{g}_recovered_share"] = recovered_share
        regions[f"{g}_class"] = cls
        params["gauges"][g] = {"column": col, "transform": tr, "direction": d, "quarter_noise_sd": round(noise, 4),
                               "gap_noise_sd": round(float(gap_noise), 4), "recovered_threshold_signed": round(float(NOISE_K * gap_noise), 4)}
    order = {"Recovered": 0, "Partial": 1, "Not recovered": 2}
    inv = {v: k for k, v in order.items()}
    regions["throughput_class"] = [inv[max(order[a], order[b])] for a, b in zip(regions.ed_class, regions.waits_class)]
    (MODELS / "recovery_classifier.json").write_text(json.dumps(params, indent=2))
    counts = {g: regions[f"{g}_class"].value_counts().to_dict() for g in list(RECOVERY_GAUGES) + ["throughput"]}
    ccls = regions.groupby("country_name").throughput_class.agg(lambda s: s.value_counts().idxmax())
    # sensitivity: noise_k 1.5 / 3, partial 0.4 / 0.6
    sens = {}
    grid_labels = []
    for k in (1.5, 2.0, 3.0):
        for ps in (0.4, 0.5, 0.6):
            labs = {}
            for g, (col, tr, d) in RECOVERY_GAUGES.items():
                gn = params["gauges"][g]["gap_noise_sd"]
                gap = np.log(regions[f"{g}_gap"]) if tr == "log" else d * regions[f"{g}_gap"]
                labs[g] = np.where(gap <= k * gn, 0, np.where(regions[f"{g}_recovered_share"] >= ps, 1, 2))
            t = np.maximum(labs["ed"], labs["waits"])
            grid_labels.append(t)
            sens[f"k={k},partial={ps}"] = {"Recovered": int((t == 0).sum()), "Partial": int((t == 1).sum()), "Not recovered": int((t == 2).sum())}
    gl = np.vstack(grid_labels)
    regions["throughput_label_stable"] = (gl == gl[0]).all(axis=0)
    regions["throughput_lost_ground_recovered"] = regions[["ed_recovered_share", "waits_recovered_share"]].min(axis=1)
    summary_q = {g: regions[f"{g}_recovered_share"].quantile([.05, .25, .5, .75, .95]).round(3).tolist() for g in RECOVERY_GAUGES}
    summary = {"params": params, "counts": counts, "n_throughput_label_stable_across_grid": int(regions.throughput_label_stable.sum()),
               "share_of_lost_ground_recovered_quantiles_p05_p25_p50_p75_p95": summary_q, "country_majority_throughput_class": ccls.value_counts().to_dict(),
               "countries_by_class": {c: sorted(ccls[ccls == c].index.tolist()) for c in ccls.unique()},
               "sensitivity_throughput_counts": sens,
               "pop_weighted_throughput_share": (regions.groupby("throughput_class").population_thousands.sum() / regions.population_thousands.sum()).round(3).to_dict()}
    return regions, summary


# ----------------------------------------------------------------------------------------------- Q3 efficiency
def fdh_gap(inp: np.ndarray, outp: np.ndarray) -> np.ndarray:
    """Free disposal hull, output orientation: best outcome achieved by any unit using <= this unit's input,
    minus this unit's outcome (0 = on the frontier)."""
    order = np.argsort(inp)
    best = np.maximum.accumulate(outp[order])
    frontier = np.empty_like(outp); frontier[order] = best
    # exact ties in input are resolved by sort order (continuous spend: ties do not occur in this data)
    return frontier - outp


def efficiency(panel: pd.DataFrame, wf: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    win = panel[panel.year.isin([2023, 2024])]
    o = win.groupby("system_id")[["elective_wait_weeks", "readmission_30d_pct", "avg_length_of_stay_days", "health_spend_per_capita_usd"]].mean()
    s = wf[wf.survey_year.isin([2023, 2024])].groupby("system_id")[["doctors_per_1000", "nurses_per_1000"]].mean()
    dims = panel.drop_duplicates("system_id").set_index("system_id")[["system_code", "country_id", "country_name", "income_group", "population_thousands"]]
    d = dims.join(o).join(s)
    d["staff_per_1000"] = d.doctors_per_1000 + d.nurses_per_1000
    z = lambda v: (v - v.mean()) / v.std()
    d["z_waits"] = -z(np.log(d.elective_wait_weeks))
    d["z_readm"] = -z(d.readmission_30d_pct)
    d["z_los"] = -z(np.log(d.avg_length_of_stay_days))
    d["outcome_score"] = d[["z_waits", "z_readm", "z_los"]].mean(axis=1)   # higher = better
    d["log_spend"] = np.log(d.health_spend_per_capita_usd)
    d["log_staff"] = np.log(d.staff_per_1000)
    d["fdh_gap_spend"] = fdh_gap(d.log_spend.values, d.outcome_score.values)
    d["fdh_gap_staff"] = fdh_gap(d.log_staff.values, d.outcome_score.values)
    d["on_frontier_spend"] = d.fdh_gap_spend <= 1e-9
    d["on_frontier_staff"] = d.fdh_gap_staff <= 1e-9
    m = smf.ols("outcome_score ~ log_spend", d).fit(cov_type="cluster", cov_kwds={"groups": d.country_id})
    ms = smf.ols("outcome_score ~ log_staff", d).fit(cov_type="cluster", cov_kwds={"groups": d.country_id})
    d["resid_spend"] = m.resid
    d["resid_staff"] = ms.resid
    d["efficiency_rank_spend"] = d.resid_spend.rank(ascending=False, method="min").astype(int)  # 1 = best outcome for its spend
    # within-country (owned) efficiency: readmission and LOS vs national peers
    for c in ["readmission_30d_pct", "avg_length_of_stay_days"]:
        d[f"{c}_vs_national_median"] = d[c] - d.groupby("country_id")[c].transform("median")
    # does LOS dominate the outcome score? (LOS is structural, beds-driven) -> sensitivity without LOS
    d["outcome_score_no_los"] = d[["z_waits", "z_readm"]].mean(axis=1)
    m2 = smf.ols("outcome_score_no_los ~ log_spend", d).fit()
    from scipy.stats import spearmanr
    cc = d.groupby("country_name")[["resid_spend", "outcome_score", "health_spend_per_capita_usd"]].mean()
    summary = {
        "window": "2023-24 means", "outcomes": "mean of z(-log waits), z(-readmission), z(-log LOS); higher = better",
        "spend_slope": {"coef_per_log_usd": round(m.params.log_spend, 3), "ci95": [round(v, 3) for v in m.conf_int().loc["log_spend"]], "r2": round(m.rsquared, 3)},
        "staff_slope": {"coef_per_log_staff": round(ms.params.log_staff, 3), "ci95": [round(v, 3) for v in ms.conf_int().loc["log_staff"]], "r2": round(ms.rsquared, 3)},
        "frontier_regions_spend": d[d.on_frontier_spend].system_code.tolist(),
        "frontier_regions_staff": d[d.on_frontier_staff].system_code.tolist(),
        "rank_corr_residual_vs_fdh": round(float(spearmanr(d.resid_spend, -d.fdh_gap_spend).statistic), 3),
        "rank_corr_with_without_los": round(float(spearmanr(m.resid, m2.resid).statistic), 3),
        "share_resid_variance_between_countries": round(float(d.groupby("country_id").resid_spend.transform("mean").var() / d.resid_spend.var()), 3),
        "best_countries_for_spend": cc.resid_spend.nlargest(5).round(3).to_dict(),
        "worst_countries_for_spend": cc.resid_spend.nsmallest(5).round(3).to_dict(),
        "high_income_spend_vs_outcome_r": round(float(cc.join(d.groupby("country_name").income_group.first()).query("income_group == 'High income'")[["health_spend_per_capita_usd", "outcome_score"]].corr().iloc[0, 1]), 3),
    }
    (MODELS / "efficiency_frontier.json").write_text(json.dumps({
        "outcome_definition": summary["outcomes"], "window": summary["window"],
        "standardisation": {"log_waits": [float(np.log(d.elective_wait_weeks).mean()), float(np.log(d.elective_wait_weeks).std())],
                            "readmission": [float(d.readmission_30d_pct.mean()), float(d.readmission_30d_pct.std())],
                            "log_los": [float(np.log(d.avg_length_of_stay_days).mean()), float(np.log(d.avg_length_of_stay_days).std())]},
        "regression_spend": {"intercept": float(m.params.Intercept), "log_spend": float(m.params.log_spend)},
        "regression_staff": {"intercept": float(ms.params.Intercept), "log_staff": float(ms.params.log_staff)},
        "frontier_points_spend": d[d.on_frontier_spend][["system_code", "log_spend", "outcome_score"]].round(4).to_dict("records")}, indent=2))
    return d, summary


# ------------------------------------------------------------------ critic round M12: additional strain checks
def strain_checks(panel, wf, out: pd.DataFrame) -> dict:
    """(#9) noise-based rank intervals: resample the four 2024 quarters within each region (vacancy is one survey,
    held fixed); (#9) within-country stability of strain_vs_peers 2023 vs 2024; (#10) PCA loadings and the index
    without bed supply; (#8) robust-high membership if the cut-off moves +-5 ranks; (#11) nested variance share."""
    from scipy.stats import spearmanr
    from .strategy_checks import _nested_components
    saved = json.loads((MODELS / "strain_index.json").read_text())
    m = StrainIndex(); m.mean, m.sd = saved["mean"], saved["sd"]
    q24 = panel[panel.year == LATEST]
    vac = wf[wf.survey_year == LATEST].set_index("system_id").vacancy_rate_pct
    cols = ["icu_occupancy_pct", "ed_4hr_pct", "elective_wait_weeks", "beds_per_1000"]
    arr = {sid: g[cols].to_numpy() for sid, g in q24.groupby("system_id")}
    ids = list(out.index)
    rng = np.random.default_rng(7)
    ranks = []
    for _ in range(500):
        rows = [arr[sid][rng.integers(0, len(arr[sid]), len(arr[sid]))].mean(axis=0) for sid in ids]
        df = pd.DataFrame(rows, index=ids, columns=cols).assign(vacancy_rate_pct=vac.reindex(ids).values)
        ranks.append(m.score(df).rank(ascending=False).to_numpy())
    ranks = np.array(ranks)
    noise_lo, noise_hi = np.percentile(ranks, [5, 95], axis=0)
    out["noise_rank_p05"], out["noise_rank_p95"] = noise_lo.round().astype(int), noise_hi.round().astype(int)
    x23 = region_year_inputs(panel, wf, 2023)
    c23 = m.components(x23)
    peer23 = c23 - c23.groupby(x23.country_id).transform("mean")
    sv23 = (peer23 * pd.Series(m.weights)).sum(axis=1) / sum(m.weights.values())
    peer_rho = float(spearmanr(out.strain_vs_peers, sv23.reindex(out.index)).statistic)
    zcols = [f"z_{k}" for k in STRAIN_COMPONENTS]
    z = out[zcols].to_numpy()
    evals, evecs = np.linalg.eigh(np.corrcoef(z.T))
    o = np.argsort(evals)[::-1]
    pc1 = evecs[:, o[0]] * np.sign(evecs[:, o[0]].sum())
    w_nb = np.array([0 if k == "bed_supply" else 0.25 for k in STRAIN_COMPONENTS])
    s_nb = z @ w_nb
    q = len(out) // 4
    cutoff = {f"rank_p95 <= {q + d}": int((out.rank_p95 <= q + d).sum()) for d in (-5, 0, 5)}
    qd = q24[["system_id", "country_id"] + cols].copy()
    qd["vacancy_rate_pct"] = qd.system_id.map(vac)
    qd["v"] = m.score(qd).to_numpy()
    c, r, e = _nested_components(qd, "v")
    return {"noise_rank_interval_width_90_median": int(np.median(noise_hi - noise_lo)),
            "noise_rank_interval_top5": out.nsmallest(5, "strain_rank")[["system_code", "strain_rank", "noise_rank_p05", "noise_rank_p95", "rank_p05", "rank_p95"]].to_dict("records"),
            "within_country_peer_strain_spearman_2023_vs_2024": round(peer_rho, 3),
            "pca_explained_share": [round(float(v / evals.sum()), 3) for v in evals[o]],
            "pc1_loadings": dict(zip(STRAIN_COMPONENTS, np.round(pc1, 3).tolist())),
            "spearman_with_vs_without_beds": round(float(spearmanr(out.strain, s_nb).statistic), 3),
            "robust_high_count_by_cutoff": cutoff,
            "nested_share_between_countries": round(c / (c + r), 3), "nested_share_regional": round(r / (c + r), 3),
            "icu_direction_note": "ICU occupancy is a strain component in the brief's specification (higher = less headroom); in 2024 it correlates -0.49 with ED shortfall and -0.33 with bed shortage, so the index partly offsets itself (see PC1 loadings)."}


# ------------------------------------------------------------------ critic round M12 (#13): country-level efficiency
def efficiency_country(eff: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Efficiency judged between countries (within-country spend CV ~3.6% is noise), within income group, with a
    LOS-free outcome as primary (LOS is structural). Country value = mean of its regions. FDH frontier within each
    income group; frontier membership bootstrapped by resampling regions within countries (300 reps)."""
    agg = eff.groupby("country_name").agg(income_group=("income_group", "first"), outcome_nolos=("outcome_score_no_los", "mean"),
                                          outcome_all=("outcome_score", "mean"), spend=("health_spend_per_capita_usd", "mean"),
                                          staff=("staff_per_1000", "mean"), n=("system_code", "size"))
    agg["log_spend"], agg["log_staff"] = np.log(agg.spend), np.log(agg.staff)
    m = smf.ols("outcome_nolos ~ log_spend + C(income_group)", agg).fit(cov_type="HC3")
    agg["resid_nolos"] = m.resid
    m_all = smf.ols("outcome_all ~ log_spend + C(income_group)", agg).fit(cov_type="HC3")
    agg["resid_all"] = m_all.resid
    agg["fdh_gap_spend_in_group"] = np.nan
    for g, d in agg.groupby("income_group"):
        agg.loc[d.index, "fdh_gap_spend_in_group"] = fdh_gap(d.log_spend.to_numpy(), d.outcome_nolos.to_numpy())
    agg["on_frontier_in_group"] = agg.fdh_gap_spend_in_group <= 1e-9
    rng = np.random.default_rng(11)
    hits = pd.Series(0.0, index=agg.index)
    groups = {c: d for c, d in eff.groupby("country_name")}
    reps = 300
    for _ in range(reps):
        rows = []
        for c, d in groups.items():
            idx = rng.integers(0, len(d), len(d))
            rows.append((c, d.outcome_score_no_los.to_numpy()[idx].mean(), d.health_spend_per_capita_usd.to_numpy()[idx].mean()))
        a = pd.DataFrame(rows, columns=["c", "o", "s"]).set_index("c")
        a["inc"] = agg.income_group
        for g, d in a.groupby("inc"):
            hits[d.index] += (fdh_gap(np.log(d.s.to_numpy()), d.o.to_numpy()) <= 1e-9)
    agg["frontier_membership_share"] = hits / reps
    ms_ = smf.ols("outcome_nolos ~ log_staff + C(income_group)", agg).fit(cov_type="HC3")
    agg["resid_staff_nolos"] = ms_.resid
    # residual rank intervals: resample regions within countries, refit, rank
    rk = []
    for _ in range(300):
        rows = []
        for c, d in groups.items():
            idx = rng.integers(0, len(d), len(d))
            rows.append((c, d.outcome_score_no_los.to_numpy()[idx].mean(), d.health_spend_per_capita_usd.to_numpy()[idx].mean()))
        a = pd.DataFrame(rows, columns=["c", "o", "s"]).set_index("c").join(agg[["income_group"]])
        a["ls"] = np.log(a.s)
        f = smf.ols("o ~ ls + C(income_group)", a).fit()
        rk.append(f.resid.rank(ascending=False))
    rk = pd.concat(rk, axis=1)
    agg["resid_rank"] = agg.resid_nolos.rank(ascending=False)
    agg["resid_rank_p05"], agg["resid_rank_p95"] = rk.quantile(0.05, axis=1), rk.quantile(0.95, axis=1)
    lo, hi = m.conf_int().loc["log_spend"]
    hi_inc = agg[agg.income_group == "High income"]
    r_hi = float(hi_inc[["log_spend", "outcome_nolos"]].corr().iloc[0, 1])
    summary = {"level": "32 countries (mean of regions), 2023-24", "primary_outcome": "mean of z(-log waits), z(-readmission); LOS excluded (structural)",
               "spend_coef_within_income_group": {"coef_per_log_usd": round(m.params.log_spend, 3), "ci95": [round(lo, 3), round(hi, 3)], "p": round(m.pvalues.log_spend, 4), "n": 32},
               "high_income_corr_log_spend_vs_outcome_nolos": {"r": round(r_hi, 3), "n": len(hi_inc)},
               "frontier_countries_in_group": agg[agg.on_frontier_in_group].index.tolist(),
               "robust_frontier_countries_share_ge_0.8": agg[agg.frontier_membership_share >= 0.8].index.tolist(),
               "best_resid_nolos": agg.resid_nolos.nlargest(5).round(3).to_dict(), "worst_resid_nolos": agg.resid_nolos.nsmallest(5).round(3).to_dict(),
               "rank_corr_with_vs_without_los": round(float(agg.resid_nolos.rank().corr(agg.resid_all.rank())), 3),
               "staff_coef_within_income_group": {"coef_per_log_staff": round(ms_.params.log_staff, 3),
                                                  "ci95": [round(v, 3) for v in ms_.conf_int().loc["log_staff"]], "p": round(ms_.pvalues.log_staff, 4), "n": 32},
               "clearly_best_rank_p95_le_8": agg[agg.resid_rank_p95 <= 8].index.tolist(),
               "clearly_worst_rank_p05_ge_25": agg[agg.resid_rank_p05 >= 25].index.tolist(),
               "rank_intervals": agg[["resid_rank", "resid_rank_p05", "resid_rank_p95"]].round(0).astype(int).sort_values("resid_rank").to_dict("index"),
               "south_korea_note": "On its income group's spend frontier only because it is the lowest high-income spender (frontier by construction); its outcome residual is among the worst",
               "caveats": ["nominal USD, not PPP", "lowest spender in each income group is on its frontier by construction",
                           "within-country efficiency is read from readmission/LOS vs national peers (impact module)"]}
    agg.reset_index().to_parquet(PROCESSED / "country_efficiency.parquet", index=False)
    return agg, summary


def run():
    MODELS.mkdir(parents=True, exist_ok=True)
    panel = pd.read_parquet(PROCESSED / "panel.parquet")
    wf = pd.read_parquet(PROCESSED / "workforce.parquet")
    strain, s1 = strain_results(panel, wf)
    s1["checks_m12"] = strain_checks(panel, wf, strain)
    rec, s2 = classify_recovery(panel)
    eff, s3 = efficiency(panel, wf)
    _, s3c = efficiency_country(eff)
    s3 = {"country_level_primary": s3c, "region_level_superseded": s3}
    s2["per_gauge_counts_primary"] = {g: rec[f"{g}_class"].value_counts().to_dict() for g in ["ed", "waits", "icu"]}
    cw = rec.groupby("country_name").waits_recovered_share.mean()
    cwc = rec.groupby("country_name").waits_class.agg(lambda s: s.value_counts().idxmax())
    s2["waits_by_country"] = {"country_majority_class_counts": cwc.value_counts().to_dict(),
                              "country_mean_share_recovered_quantiles": cw.quantile([.1, .5, .9]).round(3).tolist(),
                              "within_country_sd_of_share_recovered": round(float((rec.waits_recovered_share - rec.groupby("country_name").waits_recovered_share.transform("mean")).std()), 3),
                              "between_country_sd_of_share_recovered": round(float(cw.std()), 3),
                              "note": "Waits recovery differs between countries, not between regions within a country (regional share of the gap 0%): region counts repeat country membership."}
    s2["grid_note"] = ("noise_k (1.5/2/3) changes no count because no region is within noise on ED; "
                       "the grid is effectively one-dimensional in the partial-share threshold")
    s2["design_note"] = ("No region recovered ED; the ED gap since 2019 is national by scenario design (regional share 2%). "
                         "Waits is the discriminating gauge.")
    scores = strain.join(rec.drop(columns=["system_code", "country_id", "country_name", "income_group", "population_thousands"])).join(
        eff.drop(columns=["system_code", "country_id", "country_name", "income_group", "population_thousands"])
           .rename(columns=lambda c: f"eff2324_{c}" if c in ("elective_wait_weeks", "readmission_30d_pct", "avg_length_of_stay_days", "health_spend_per_capita_usd") else c))
    scores.reset_index().to_parquet(PROCESSED / "region_scores.parquet", index=False)
    res = {"Q1_strain": s1, "Q2_recovery": s2, "Q3_efficiency": s3}
    (ARTIFACTS / "models_summary.json").write_text(json.dumps(res, indent=2, default=str))
    return res, scores


def main():
    res, scores = run()
    print(json.dumps(res, indent=1, default=str)[:9000])


if __name__ == "__main__":
    main()
