"""Mission 10 (revised after critic M12): SDG 12 impact assessment (brief section 6). Proxy estimates, labelled.

Per region, per year, 2023-24 means:
  bed stock B = beds_per_1000 x population_thousands ;  occupied bed-days OBD = B x 365 x occupancy (assumption)
  Benchmarks vs NATIONAL peers (what a region owns): each region's offset from its country mean is shrunk by its
  reliability (empirical Bayes); the 'best quartile' benchmark = country mean + the 25th percentile of the POOLED
  shrunk offsets across all 212 regions, so it does not depend on how many regions a country has (critic M12 #4).
  'Median' sensitivity = the country mean.
  Combined levers without double counting (critic M12 #5):
    total bed-days = OBD x [1 - (1 - g) x L_b / L]   g = readmission gap share, L_b = min(L, LOS benchmark)
    readmission part = OBD x g x L_b / L ;  LOS part = total - readmission part
Environmental factors (configs/environmental_factors.yaml) are AVERAGE footprints per bed-day: they apply only if the
released capacity is taken out of use (beds/wards closed). If it is refilled, the benefit is patients served.
Hazardous waste: WHO per bed per day -> per occupied bed-day = factor / occupancy; chosen by income group.
Spend: cited per-bed-day costs exist only for UK (marginal, GBP, 2017/18) and US (full average, USD, 2024) regions.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
import yaml

from .config import ARTIFACTS, PROCESSED, ROOT

OCC = {"low": 0.70, "central": 0.80, "high": 0.90}
COST = {  # verified 2026-11-28; see configs/environmental_factors.yaml -> cost_per_bed_day
    "United Kingdom": {"value": 346.0, "currency": "GBP", "basis": "marginal (excess bed day), NHS reference costs 2017/18 prices"},
    "United States": {"value": 3297.26, "currency": "USD", "basis": "full average (expenses per adjusted inpatient day), AHA via KFF, 2024"},
}


def factors():
    return yaml.safe_load((ROOT / "configs" / "environmental_factors.yaml").read_text(encoding="utf-8"))


def region_inputs(panel: pd.DataFrame) -> pd.DataFrame:
    w = panel[panel.year.isin([2023, 2024])]
    d = w.groupby("system_id").agg(system_code=("system_code", "first"), country_id=("country_id", "first"),
                                   country_name=("country_name", "first"), income_group=("income_group", "first"),
                                   pop_k=("population_thousands", "first"), beds_per_1000=("beds_per_1000", "mean"),
                                   readm=("readmission_30d_pct", "mean"), los=("avg_length_of_stay_days", "mean"))
    for col, src in [("readm", "readmission_30d_pct"), ("los", "avg_length_of_stay_days")]:
        resid = w[src] - w.groupby("system_id")[src].transform("mean")
        s2_noise = float((resid ** 2).sum() / (len(w) - w.system_id.nunique()))
        dev = d[col] - d.groupby("country_id")[col].transform("mean")
        s2_obs = float((dev ** 2).sum() / (len(d) - d.country_id.nunique()))
        s2_region = max(s2_obs - s2_noise / 8, 0.0)
        lam = s2_region / (s2_region + s2_noise / 8)
        d[col + "_raw"] = d[col]
        d[col] = d.groupby("country_id")[col].transform("mean") + lam * dev
        d[f"reliability_{col}"] = round(lam, 4)
        # owned gap: above the national average by more than 2 standard errors of an 8-quarter mean
        se = (s2_noise / 8) ** 0.5
        d[f"{col}_se"] = se
        d[f"{col}_owned"] = (d[col + "_raw"] - d.groupby("country_id")[col + "_raw"].transform("mean")) > 2 * se
    d["beds"] = d.beds_per_1000 * d.pop_k
    d["n_regions_in_country"] = d.groupby("country_id").system_code.transform("size")
    return d


def benchmarks(d: pd.DataFrame, benchmark: str) -> tuple[pd.Series, pd.Series]:
    out = []
    for col in ["readm", "los"]:
        cm = d.groupby("country_id")[col].transform("mean")
        if benchmark == "median":
            out.append(cm)
        else:
            q = float((d[col] - cm).quantile(0.25))  # pooled across all regions: independent of regions per country
            out.append(cm + q)
    return out[0], out[1]


def estimate(d: pd.DataFrame, benchmark: str = "best_quartile", occupancy: float = 0.80) -> pd.DataFrame:
    out = d.copy()
    out["readm_bench"], out["los_bench"] = benchmarks(d, benchmark)
    out["readm_gap_pts"] = (d.readm - out.readm_bench).clip(lower=0)
    out["los_gap_days"] = (d.los - out.los_bench).clip(lower=0)
    g = out.readm_gap_pts / 100
    lb = np.minimum(d.los, out.los_bench)
    obd = d.beds * 365 * occupancy
    out["occupied_bed_days"] = obd
    out["admissions"] = obd / d.los
    out["readmissions_avoided"] = out.admissions * g
    out["bed_days_total"] = obd * (1 - (1 - g) * lb / d.los)
    out["bed_days_readm"] = obd * g * lb / d.los
    out["bed_days_los"] = out.bed_days_total - out.bed_days_readm
    out["beds_equiv_freed"] = out.bed_days_total / (365 * occupancy)
    out["bed_days_per_100k"] = out.bed_days_total / (d.pop_k / 100)
    out["share_of_occupied_bed_days"] = out.bed_days_total / obd
    out["extra_admissions_if_refilled"] = out.bed_days_total / lb.where(lb > 0, d.los)  # refilled at the benchmark stay
    out["benchmark"], out["occupancy"] = benchmark, occupancy
    return out


def estimate_owned(d: pd.DataFrame, occupancy: float = 0.80) -> pd.DataFrame:
    """Conservative case: only gaps a region owns (above its national average beyond noise) are closed, and only to
    the national average. Regions with no owned gap contribute nothing."""
    e = estimate(d, "median", occupancy)
    g = np.where(d.readm_owned, e.readm_gap_pts / 100, 0.0)
    lb = np.where(d.los_owned, np.minimum(d.los, e.los_bench), d.los)
    obd = e.occupied_bed_days
    e["readm_gap_pts"] = g * 100
    e["los_gap_days"] = d.los - lb
    e["readmissions_avoided"] = e.admissions * g
    e["bed_days_total"] = obd * (1 - (1 - g) * lb / d.los)
    e["bed_days_readm"] = obd * g * lb / d.los
    e["bed_days_los"] = e.bed_days_total - e.bed_days_readm
    e["beds_equiv_freed"] = e.bed_days_total / (365 * occupancy)
    e["share_of_occupied_bed_days"] = e.bed_days_total / obd
    e["extra_admissions_if_refilled"] = e.bed_days_total / pd.Series(lb, index=d.index)
    e["benchmark"] = "owned gaps only, to national average"
    return e


def environmental(bed_days: float, f: dict, income_group: str = "High income", occupancy: float = 0.80) -> dict:
    c = f["carbon_kgco2e_per_bed_day"]
    hz = f["hazardous_waste_kg_per_bed_per_day"]
    if income_group == "High income":
        hz_lo = hz_hi = hz["high"]["value"]
    elif income_group == "Low income":
        hz_lo = hz_hi = hz["low"]["value"]
    else:
        hz_lo, hz_hi = hz["low"]["value"], hz["high"]["value"]
    return {"tco2e_low": bed_days * c["low"]["value"] / 1000, "tco2e_central": bed_days * c["central"]["value"] / 1000,
            "tco2e_high": bed_days * c["high"]["value"] / 1000,
            "solid_waste_t_central": bed_days * f["solid_waste_kg_per_bed_day"]["central"]["value"] / 1000,
            "hazardous_waste_t_low": bed_days * hz_lo / occupancy / 1000, "hazardous_waste_t_high": bed_days * hz_hi / occupancy / 1000}


def dist(s):
    return {"p10": round(float(s.quantile(.1)), 2), "median": round(float(s.median()), 2), "p90": round(float(s.quantile(.9)), 2)}


def run():
    panel = pd.read_parquet(PROCESSED / "panel.parquet")
    f = factors()
    d = region_inputs(panel)
    grid = {(b, k): estimate(d, b, o) for b in ["best_quartile", "median"] for k, o in OCC.items()}
    central = grid[("best_quartile", "central")]
    env = pd.DataFrame([environmental(v, f, ig) for v, ig in zip(central.bed_days_total, central.income_group)], index=central.index)
    reg = central.join(env)
    reg["bed_days_low_case"] = grid[("median", "low")].bed_days_total
    reg["bed_days_high_case"] = grid[("best_quartile", "high")].bed_days_total
    reg["tco2e_range_low_case"] = reg.bed_days_low_case * f["carbon_kgco2e_per_bed_day"]["low"]["value"] / 1000
    reg["tco2e_range_high_case"] = reg.bed_days_high_case * f["carbon_kgco2e_per_bed_day"]["high"]["value"] / 1000
    reg["cost_value_central"] = reg.apply(lambda r: r.bed_days_total * COST[r.country_name]["value"] if r.country_name in COST else np.nan, axis=1)
    reg["cost_value_low_case"] = reg.apply(lambda r: r.bed_days_low_case * COST[r.country_name]["value"] if r.country_name in COST else np.nan, axis=1)
    reg["cost_value_high_case"] = reg.apply(lambda r: r.bed_days_high_case * COST[r.country_name]["value"] if r.country_name in COST else np.nan, axis=1)
    reg["cost_currency"] = reg.country_name.map(lambda c: COST[c]["currency"] if c in COST else None)
    owned = estimate_owned(d, OCC["central"])
    reg["owned_bed_days"] = owned.bed_days_total
    reg["owned_share"] = owned.share_of_occupied_bed_days
    reg["owned_readmissions"] = owned.readmissions_avoided
    reg["owned_admissions_if_refilled"] = owned.extra_admissions_if_refilled
    reg["owned_beds_equiv"] = owned.beds_equiv_freed
    reg["readm_owned"], reg["los_owned"] = d.readm_owned, d.los_owned
    reg.reset_index().to_parquet(PROCESSED / "region_impact.parquet", index=False)

    unshrunk = estimate(d.assign(readm=d.readm_raw, los=d.los_raw), "best_quartile", OCC["central"])
    nreg = reg.groupby("n_regions_in_country").share_of_occupied_bed_days.mean().round(4).to_dict()

    def example(row):
        return {"system_code": row.system_code, "readm": round(row.readm, 2), "readm_bench": round(row.readm_bench, 2), "readm_gap_pts": round(row.readm_gap_pts, 2),
                "los": round(row.los, 2), "los_bench": round(row.los_bench, 2), "share_of_occupied_bed_days_pct": round(100 * row.share_of_occupied_bed_days, 2),
                "bed_days_central": round(row.bed_days_total), "bed_days_readm": round(row.bed_days_readm), "bed_days_los": round(row.bed_days_los),
                "bed_days_low_case": round(row.bed_days_low_case), "bed_days_high_case": round(row.bed_days_high_case),
                "beds_equiv_freed": round(row.beds_equiv_freed, 1), "readmissions_avoided": round(row.readmissions_avoided),
                "extra_admissions_if_refilled": round(row.extra_admissions_if_refilled),
                "if_beds_closed_tco2e_low_central_high": [round(row.tco2e_low), round(row.tco2e_central), round(row.tco2e_high)],
                "if_beds_closed_solid_waste_t": round(row.solid_waste_t_central), "if_beds_closed_hazardous_waste_t": [round(row.hazardous_waste_t_low, 1), round(row.hazardous_waste_t_high, 1)],
                "cost_value": [round(row.cost_value_low_case), round(row.cost_value_central), round(row.cost_value_high_case)] if row.country_name in COST else None,
                "cost_currency_basis": COST.get(row.country_name)}

    uk = reg[reg.country_name == "United Kingdom"].sort_values("share_of_occupied_bed_days")
    has_owned = reg[(reg.readm_owned | reg.los_owned)]
    uk_owned = has_owned[has_owned.country_name == "United Kingdom"].sort_values("owned_bed_days")
    summary = {
        "method": "Bed-days from readmission and LOS gaps vs national peers (pooled best-quartile benchmark, shrinkage-adjusted); combined without double counting",
        "all_212_regions": {"share_of_occupied_bed_days_pct": dist(reg.share_of_occupied_bed_days * 100), "bed_days_per_100k": dist(reg.bed_days_per_100k),
                            "readm_gap_pts": dist(reg.readm_gap_pts), "los_gap_days": dist(reg.los_gap_days)},
        "share_of_bed_days_from_los_lever": round(float(reg.bed_days_los.sum() / reg.bed_days_total.sum()), 3),
        "share_of_bed_days_from_readm_lever": round(float(reg.bed_days_readm.sum() / reg.bed_days_total.sum()), 3),
        "sensitivity_median_share_pct": {f"{b}|occ={k}": round(float(g.share_of_occupied_bed_days.median() * 100), 2) for (b, k), g in grid.items()},
        "share_by_regions_per_country": nreg,
        "reliability_shrinkage": {"readm": float(reg.reliability_readm.iloc[0]), "los": float(reg.reliability_los.iloc[0])},
        "shrinkage_effect_median_share_pct": {"shrunk": round(float(reg.share_of_occupied_bed_days.median() * 100), 2),
                                              "unshrunk": round(float(unshrunk.share_of_occupied_bed_days.median() * 100), 2)},
        "owned_case": {"regions_with_owned_los_gap": int(reg.los_owned.sum()), "regions_with_owned_readm_gap": int(reg.readm_owned.sum()),
                       "regions_with_any_owned_gap": int(len(has_owned)),
                       "share_pct_among_owned_regions": dist(has_owned.owned_share * 100),
                       "share_pct_all_212": dist(reg.owned_share * 100),
                       "note": "Close only gaps above the national average beyond 2 SE (8-quarter mean), to the national average"},
        "uk_owned_example": (lambda r: {"system_code": r.system_code, "readm_owned": bool(r.readm_owned), "los_owned": bool(r.los_owned),
                                        "readm": round(r.readm, 2), "los": round(r.los, 2),
                                        "owned_bed_days": round(r.owned_bed_days), "owned_share_pct": round(100 * r.owned_share, 2),
                                        "owned_readmissions": round(r.owned_readmissions), "owned_beds_equiv": round(r.owned_beds_equiv),
                                        "owned_admissions_if_refilled": round(r.owned_admissions_if_refilled),
                                        "ambition_bed_days": round(r.bed_days_total), "ambition_share_pct": round(100 * r.share_of_occupied_bed_days, 2),
                                        "cost_owned_gbp": round(r.owned_bed_days * COST["United Kingdom"]["value"]),
                                        "tco2e_owned_low_high": [round(r.owned_bed_days * 37.9 / 1000), round(r.owned_bed_days * 125 / 1000)]})(uk_owned.iloc[len(uk_owned) // 2]) if len(uk_owned) else None,
        "uk_median_example": example(uk.iloc[len(uk) // 2]),
        "uk_largest_example": example(uk.iloc[-1]),
        "factors_note": "Carbon factors are three published settings (English trust 2022-23; US acute unit FY2017; whole-NHS average), not a probability range. They are average footprints and apply only if the released capacity is taken out of use.",
        "cost_note": "Cited cost per bed-day only for UK (GBP 346, marginal, 2017/18) and US (USD 3,297, full average, 2024); not estimated elsewhere.",
        "not_estimated": f["not_estimated"],
    }
    (ARTIFACTS / "impact_summary.json").write_text(json.dumps(summary, indent=2, default=str))
    return reg, summary


def main():
    reg, s = run()
    print(json.dumps(s, indent=1, default=str))


if __name__ == "__main__":
    main()
