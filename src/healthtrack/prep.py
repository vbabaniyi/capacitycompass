"""Mission 4: harmonised analysis tables written to data/processed/. Raw data is never modified.

Outputs
- panel.parquet: region x quarter (5,936 rows). Performance + dimensions + workforce aligned two ways:
    wf_*      : survey of the SAME calendar year (fieldwork Q4, so for Q1-Q3 it is measured after the quarter)
    wf_prev_* : survey of the PREVIOUS year (known before every quarter of this year; use for lead-lag claims)
- workforce.parquet: region x survey year (1,484 rows) with dimensions.
- regions.parquet: one row per region (212) with baseline (2018-19), acute, recovery, post and 2024 means.
"""
from __future__ import annotations

import pandas as pd

from .config import PERF_METRICS, PROCESSED, WF_METRICS
from .data import performance_panel, workforce_panel

BASE_YEARS = (2018, 2019)  # D010
LATEST_YEAR = 2024
DIM_COLS = ["system_id", "system_code", "system_name", "area_type", "population_thousands", "hospitals_count",
            "country_id", "iso3", "country_name", "who_region", "income_group", "is_oecd_member", "is_eu_member",
            "healthcare_model", "population_millions"]


def build_panel() -> pd.DataFrame:
    pp = performance_panel()
    ww = workforce_panel()[["system_id", "survey_year"] + WF_METRICS]
    same = ww.rename(columns={m: f"wf_{m}" for m in WF_METRICS}).rename(columns={"survey_year": "year"})
    prev = ww.assign(year=ww.survey_year + 1).drop(columns="survey_year").rename(columns={m: f"wf_prev_{m}" for m in WF_METRICS})
    panel = (pp.merge(same, on=["system_id", "year"], how="left", validate="many_to_one")
               .merge(prev, on=["system_id", "year"], how="left", validate="many_to_one"))
    panel["period"] = "other"
    panel.loc[panel.year.isin(BASE_YEARS), "period"] = "baseline"
    panel.loc[panel.year == LATEST_YEAR, "period"] = "latest"
    panel["total_beds"] = panel.beds_per_1000 * panel.population_thousands  # beds = per-1000 rate x thousands of people
    panel = panel.sort_values(["system_id", "date_id"]).reset_index(drop=True)
    return panel


def build_regions(panel: pd.DataFrame, wf: pd.DataFrame) -> pd.DataFrame:
    dims = panel.drop_duplicates("system_id").set_index("system_id")[[c for c in DIM_COLS if c != "system_id"]]
    parts = [dims]
    windows = {"base": panel.year.isin(BASE_YEARS), "acute": panel.pandemic_phase == "Acute Pandemic",
               "recovery": panel.pandemic_phase == "Recovery", "post": panel.pandemic_phase == "Post-Pandemic",
               "latest": panel.year == LATEST_YEAR}
    for name, mask in windows.items():
        parts.append(panel[mask].groupby("system_id")[PERF_METRICS + ["total_beds"]].mean().add_prefix(f"{name}_"))
    wwin = {"base": wf.survey_year.isin(BASE_YEARS), "peak": wf.survey_year.isin([2021, 2022]),
            "latest": wf.survey_year == LATEST_YEAR}
    for name, mask in wwin.items():
        parts.append(wf[mask].groupby("system_id")[WF_METRICS].mean().add_prefix(f"{name}_"))
    regions = pd.concat(parts, axis=1).reset_index()
    return regions


def main():
    PROCESSED.mkdir(parents=True, exist_ok=True)
    panel = build_panel()
    wf = workforce_panel()
    regions = build_regions(panel, wf)
    panel.to_parquet(PROCESSED / "panel.parquet", index=False)
    wf.to_parquet(PROCESSED / "workforce.parquet", index=False)
    regions.to_parquet(PROCESSED / "regions.parquet", index=False)
    print(f"panel {panel.shape}, workforce {wf.shape}, regions {regions.shape}")
    print("wf_ nulls:", int(panel.filter(like="wf_burnout").isna().sum().sum()),
          "| wf_prev_ nulls (2018 has no prior survey):", int(panel.wf_prev_burnout_index.isna().sum()))


if __name__ == "__main__":
    main()
