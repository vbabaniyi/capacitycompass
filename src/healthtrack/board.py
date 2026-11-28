"""Assemble one row per region with everything the board view needs (precomputed; the app never recomputes models).
Own-vs-shared split per gauge, 2024 level, signed so that positive = worse:
  national part = country mean - all-region mean ; own part = region - country mean.
The own part is flagged as beyond noise if |own| > 2 x SE, SE = quarterly noise SD / sqrt(4) (2024 = 4 quarters)."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from .config import ARTIFACTS, PROCESSED

GAUGES = {  # key: (column, log?, sign so that + = worse, label, unit)
    "ed": ("ed_4hr_pct", False, -1, "ED seen within 4 hours", "pts"),
    "waits": ("elective_wait_weeks", True, +1, "Elective wait", "%"),
    "icu": ("icu_occupancy_pct", False, +1, "ICU occupancy", "pts"),
    "readm": ("readmission_30d_pct", False, +1, "30-day readmission", "pts"),
    "los": ("avg_length_of_stay_days", True, +1, "Length of stay", "%"),
}


def own_vs_shared(panel: pd.DataFrame) -> pd.DataFrame:
    vc = json.loads((ARTIFACTS / "variance_components.json").read_text())
    late = panel[panel.year == 2024]
    out = late.groupby("system_id").agg(country_id=("country_id", "first")).copy()
    for g, (col, lg, sgn, _, _) in GAUGES.items():
        x = late.groupby("system_id")[col].mean()
        v = np.log(x) if lg else x
        cm = v.groupby(out.country_id).transform("mean")
        gm = v.mean()
        nat, own = sgn * (cm - gm), sgn * (v - cm)
        se = vc[col]["level_2024"]["sd_quarter_noise"] / 2
        scale = 100 if lg else 1  # log differences shown as approx % differences
        out[f"{g}_value"] = x
        out[f"{g}_country_mean"] = np.exp(cm) if lg else cm
        out[f"{g}_national_part"] = nat * scale
        out[f"{g}_own_part"] = own * scale
        out[f"{g}_own_se"] = se * scale
        out[f"{g}_own_beyond_noise"] = own.abs() > 2 * se
        out[f"{g}_own_rank_in_country"] = (sgn * v).groupby(out.country_id).rank(ascending=False, method="min")  # 1 = worst
    out["n_regions_in_country"] = out.groupby("country_id").country_id.transform("size")
    return out.drop(columns="country_id")


def build() -> pd.DataFrame:
    panel = pd.read_parquet(PROCESSED / "panel.parquet")
    scores = pd.read_parquet(PROCESSED / "region_scores.parquet").set_index("system_id")
    impact = pd.read_parquet(PROCESSED / "region_impact.parquet").set_index("system_id")
    ovs = own_vs_shared(panel)
    impact = impact.rename(columns={"readm": "readm_2324", "los": "los_2324"})  # shrinkage-adjusted 2023-24 inputs of the gaps
    keep_imp = ["readm_owned", "los_owned", "owned_bed_days", "owned_share", "owned_readmissions", "owned_beds_equiv",
                "owned_admissions_if_refilled", "readm_2324", "los_2324", "readm_bench", "los_bench", "readm_gap_pts", "los_gap_days", "readmissions_avoided", "bed_days_readm", "bed_days_los",
                "bed_days_total", "bed_days_low_case", "bed_days_high_case", "beds_equiv_freed", "extra_admissions_if_refilled",
                "tco2e_low", "tco2e_central", "tco2e_high", "solid_waste_t_central", "hazardous_waste_t_low", "hazardous_waste_t_high",
                "share_of_occupied_bed_days", "beds", "cost_value_central", "cost_value_low_case", "cost_value_high_case", "cost_currency"]
    b = scores.join(ovs).join(impact[keep_imp])
    b.reset_index().to_parquet(PROCESSED / "region_board.parquet", index=False)
    return b


def advice_counts(b: pd.DataFrame) -> dict:
    """How many regions each recommendation rule fires for (authority-level view; Mission 16 review)."""
    from .advice import recommendations
    counts = {}
    for r in b.reset_index().to_dict("records"):
        for x in recommendations(r):
            k = f"{x['kind']}: {x['headline']}"
            counts[k] = counts.get(k, 0) + 1
    return {"rule_counts": dict(sorted(counts.items(), key=lambda kv: -kv[1])), "n_regions": int(len(b))}


def main():
    b = build()
    (ARTIFACTS / "advice_counts.json").write_text(json.dumps(advice_counts(b), indent=1))
    print(b.shape, int(b.filter(like="_own_beyond_noise").sum().sum()), "own-part flags beyond noise")
    print(b.filter(like="_own_beyond_noise").mean().round(3).to_dict())


if __name__ == "__main__":
    main()
