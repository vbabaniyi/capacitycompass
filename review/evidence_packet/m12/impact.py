"""Mission 10: SDG 12 impact assessment (brief section 6). Proxy estimates, labelled as estimates.

Arithmetic (per region, per year, 2023-24 means):
  bed stock B            = beds_per_1000 x population_thousands
  occupied bed-days OBD  = B x 365 x occupancy           (occupancy: explicit assumption, not in data)
  admissions             = OBD / LOS                      (not used directly)
  Lever R (readmissions): gap_r = max(0, r - benchmark_r) as a share of admissions.
      readmissions avoided = admissions x gap_r ;  bed-days released = readmissions avoided x LOS = OBD x gap_r
      (assumes a readmission stays the region's average LOS)
  Lever L (length of stay): bed-days released = admissions x max(0, LOS - benchmark_LOS) = OBD x (1 - bench/LOS)
Benchmarks are NATIONAL peers (what a region owns, flagship; D012/D019): best quartile (primary) or median.
Countries with 4 regions: 'best quartile' = 25th percentile by linear interpolation (between best and second best).
Environmental factors from configs/environmental_factors.yaml (cited). Released bed-days are capacity: emissions are
avoided only if the capacity is not refilled; otherwise the benefit is patients served (both reported).
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
import yaml

from .config import ARTIFACTS, PROCESSED, ROOT

OCC = {"low": 0.70, "central": 0.80, "high": 0.90}


def factors():
    return yaml.safe_load((ROOT / "configs" / "environmental_factors.yaml").read_text(encoding="utf-8"))


def region_inputs(panel: pd.DataFrame) -> pd.DataFrame:
    w = panel[panel.year.isin([2023, 2024])]
    d = w.groupby("system_id").agg(system_code=("system_code", "first"), country_id=("country_id", "first"),
                                   country_name=("country_name", "first"), income_group=("income_group", "first"),
                                   pop_k=("population_thousands", "first"), beds_per_1000=("beds_per_1000", "mean"),
                                   readm=("readmission_30d_pct", "mean"), los=("avg_length_of_stay_days", "mean"))
    # Empirical-Bayes shrinkage of each region's offset from its country mean (winner's-curse guard): the observed
    # 8-quarter mean contains quarterly noise, so best-quartile benchmarks and gaps would be inflated.
    # lambda = s2_region / (s2_region + s2_noise / 8), estimated from the data.
    d["reliability"] = np.nan
    for col in ["readm", "los"]:
        src = "readmission_30d_pct" if col == "readm" else "avg_length_of_stay_days"
        resid = w[src] - w.groupby("system_id")[src].transform("mean")
        s2_noise = float((resid ** 2).sum() / (len(w) - w.system_id.nunique()))
        dev = d[col] - d.groupby("country_id")[col].transform("mean")
        s2_obs = float((dev ** 2).sum() / (len(d) - d.country_id.nunique()))
        s2_region = max(s2_obs - s2_noise / 8, 0.0)
        lam = s2_region / (s2_region + s2_noise / 8)
        d[col + "_raw"] = d[col]
        d[col] = d.groupby("country_id")[col].transform("mean") + lam * dev
        d[f"reliability_{col}"] = round(lam, 4)
    d = d.drop(columns="reliability")
    d["beds"] = d.beds_per_1000 * d.pop_k
    d["n_regions_in_country"] = d.groupby("country_id").system_code.transform("size")
    return d


def estimate(d: pd.DataFrame, benchmark: str = "best_quartile", occupancy: float = 0.80) -> pd.DataFrame:
    q = 0.25 if benchmark == "best_quartile" else 0.5
    out = d.copy()
    out["readm_bench"] = d.groupby("country_id").readm.transform(lambda s: s.quantile(q))
    out["los_bench"] = d.groupby("country_id").los.transform(lambda s: s.quantile(q))
    out["readm_gap_pts"] = (d.readm - out.readm_bench).clip(lower=0)
    out["los_gap_days"] = (d.los - out.los_bench).clip(lower=0)
    obd = d.beds * 365 * occupancy
    out["occupied_bed_days"] = obd
    out["admissions"] = obd / d.los
    out["readmissions_avoided"] = out.admissions * out.readm_gap_pts / 100
    out["bed_days_readm"] = obd * out.readm_gap_pts / 100
    out["bed_days_los"] = obd * (1 - out.los_bench.where(out.los_gap_days > 0, d.los) / d.los)
    out["bed_days_total"] = out.bed_days_readm + out.bed_days_los
    out["beds_equiv_freed"] = out.bed_days_total / (365 * occupancy)
    out["bed_days_per_100k"] = out.bed_days_total / (d.pop_k / 100)
    out["share_of_occupied_bed_days"] = out.bed_days_total / obd
    # patients-served view: if released bed-days are refilled at the region's average LOS
    out["extra_admissions_if_refilled"] = out.bed_days_total / d.los
    out["benchmark"], out["occupancy"] = benchmark, occupancy
    return out


def environmental(bed_days: float, f: dict) -> dict:
    c = f["carbon_kgco2e_per_bed_day"]
    return {"tco2e_low": bed_days * c["low"]["value"] / 1000, "tco2e_central": bed_days * c["central"]["value"] / 1000,
            "tco2e_high": bed_days * c["high"]["value"] / 1000,
            "solid_waste_t_central": bed_days * f["solid_waste_kg_per_bed_day"]["central"]["value"] / 1000,
            "hazardous_waste_t_low": bed_days * f["hazardous_waste_kg_per_bed_per_day"]["low"]["value"] / 1000,
            "hazardous_waste_t_high": bed_days * f["hazardous_waste_kg_per_bed_per_day"]["high"]["value"] / 1000}


def run():
    panel = pd.read_parquet(PROCESSED / "panel.parquet")
    f = factors()
    d = region_inputs(panel)
    grid = {}
    for b in ["best_quartile", "median"]:
        for k, o in OCC.items():
            grid[(b, k)] = estimate(d, b, o)
    central = grid[("best_quartile", "central")]
    env = pd.DataFrame([environmental(v, f) for v in central.bed_days_total], index=central.index)
    reg = central.join(env)
    reg["tco2e_range_low_case"] = grid[("median", "low")].bed_days_total * f["carbon_kgco2e_per_bed_day"]["low"]["value"] / 1000
    reg["tco2e_range_high_case"] = grid[("best_quartile", "high")].bed_days_total * f["carbon_kgco2e_per_bed_day"]["high"]["value"] / 1000
    reg["bed_days_low_case"] = grid[("median", "low")].bed_days_total
    reg["bed_days_high_case"] = grid[("best_quartile", "high")].bed_days_total
    reg.reset_index().to_parquet(PROCESSED / "region_impact.parquet", index=False)

    def dist(s):
        return {"p10": round(float(s.quantile(.1)), 1), "median": round(float(s.median()), 1), "p90": round(float(s.quantile(.9)), 1)}

    with_gap = reg[reg.bed_days_total > 0]
    summary = {
        "method": __doc__.strip().splitlines()[0],
        "regions_with_any_gap_vs_best_quartile": int((reg.bed_days_total > 0).sum()),
        "regions_with_readm_gap": int((reg.readm_gap_pts > 0).sum()),
        "readm_gap_pts_among_gapped": dist(reg.readm_gap_pts[reg.readm_gap_pts > 0]),
        "los_gap_days_among_gapped": dist(reg.los_gap_days[reg.los_gap_days > 0]),
        "share_of_bed_days_from_readmission_lever": round(float(reg.bed_days_readm.sum() / reg.bed_days_total.sum()), 3),
        "per_region_central": {"bed_days": dist(with_gap.bed_days_total), "bed_days_per_100k": dist(with_gap.bed_days_per_100k),
                               "share_of_occupied_bed_days_pct": dist(with_gap.share_of_occupied_bed_days * 100),
                               "beds_equiv_freed": dist(with_gap.beds_equiv_freed), "readmissions_avoided": dist(with_gap.readmissions_avoided),
                               "tco2e_central": dist(with_gap.tco2e_central)},
        "sensitivity_median_region_share_pct": {f"{b}|occ={k}": round(float((g.share_of_occupied_bed_days[g.bed_days_total > 0]).median() * 100), 2)
                                                for (b, k), g in grid.items()},
        "note_share_invariant_to_occupancy": "share of occupied bed-days does not depend on occupancy; absolute bed-days scale linearly with it",
        "factors_used": {"carbon_low_central_high": [f["carbon_kgco2e_per_bed_day"][k]["value"] for k in ("low", "central", "high")],
                         "solid_waste_central": f["solid_waste_kg_per_bed_day"]["central"]["value"],
                         "hazardous_low_high": [f["hazardous_waste_kg_per_bed_per_day"][k]["value"] for k in ("low", "high")],
                         "not_estimated": f["not_estimated"]},
    }
    summary["reliability_shrinkage"] = {"readm": float(reg.reliability_readm.iloc[0]), "los": float(reg.reliability_los.iloc[0])}
    unshrunk = d.assign(readm=d.readm_raw, los=d.los_raw)
    u = estimate(unshrunk, "best_quartile", OCC["central"])
    summary["winners_curse_effect"] = {"median_share_pct_shrunk": round(float((central.share_of_occupied_bed_days[central.bed_days_total > 0]).median() * 100), 2),
                                       "median_share_pct_unshrunk": round(float((u.share_of_occupied_bed_days[u.bed_days_total > 0]).median() * 100), 2)}
    # illustrative region for the board: the UK region with the largest readmission gap (shows both levers)
    uk = reg[reg.country_name == "United Kingdom"].sort_values(["readm_gap_pts", "bed_days_total"], ascending=False)
    ex = uk.iloc[0]
    summary["example_region"] = {
        "system_code": ex.system_code, "readm": round(ex.readm, 2), "readm_raw": round(ex.readm_raw, 2), "los_raw": round(ex.los_raw, 2),
        "bed_days_readm": round(ex.bed_days_readm), "bed_days_los": round(ex.bed_days_los), "readm_bench": round(ex.readm_bench, 2), "readm_gap_pts": round(ex.readm_gap_pts, 2),
        "los": round(ex.los, 2), "los_bench": round(ex.los_bench, 2),
        "bed_days_central": round(ex.bed_days_total), "bed_days_low_case": round(ex.bed_days_low_case), "bed_days_high_case": round(ex.bed_days_high_case),
        "beds_equiv_freed": round(ex.beds_equiv_freed, 1), "readmissions_avoided": round(ex.readmissions_avoided),
        "extra_admissions_if_refilled": round(ex.extra_admissions_if_refilled),
        "tco2e_low_central_high": [round(ex.tco2e_low), round(ex.tco2e_central), round(ex.tco2e_high)],
        "tco2e_widest_range": [round(ex.tco2e_range_low_case), round(ex.tco2e_range_high_case)],
        "solid_waste_t": round(ex.solid_waste_t_central, 1), "hazardous_waste_t": [round(ex.hazardous_waste_t_low, 1), round(ex.hazardous_waste_t_high, 1)]}
    (ARTIFACTS / "impact_summary.json").write_text(json.dumps(summary, indent=2, default=str))
    return reg, summary


def main():
    reg, s = run()
    print(json.dumps(s, indent=1, default=str))


if __name__ == "__main__":
    main()
