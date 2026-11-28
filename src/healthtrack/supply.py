"""Mission 5/13: supply-availability figures for the analytical report (beds, ICU headroom, staff, vacancies)."""
import json

import pandas as pd

from .config import ARTIFACTS, PROCESSED


def run() -> dict:
    p = pd.read_parquet(PROCESSED / "panel.parquet")
    w = pd.read_parquet(PROCESSED / "workforce.parquet")
    pk = p[p.year_quarter == "2021 Q1"]  # ICU peak quarter (Mission 2)
    l = p[p.year == 2024].groupby("system_id").agg(icu=("icu_occupancy_pct", "mean"), beds=("beds_per_1000", "mean"), inc=("income_group", "first"))
    v22, v24 = w[w.survey_year == 2022], w[w.survey_year == 2024]
    return {
        "icu_over_90_at_peak_regions": int((pk.icu_occupancy_pct > 90).sum()),
        "icu_over_85_at_peak_regions": int((pk.icu_occupancy_pct > 85).sum()),
        "icu_over_85_at_peak_by_income": pk[pk.icu_occupancy_pct > 85].income_group.value_counts().to_dict(),
        "icu_over_85_2024_regions": int((l.icu > 85).sum()),
        "icu_headroom_2024_mean_pts": round(100 - l.icu.mean(), 1),
        "beds_2018_2024": [round(p[p.year == 2018].beds_per_1000.mean(), 2), round(p[p.year == 2024].beds_per_1000.mean(), 2)],
        "beds_by_income_2024": l.groupby("inc").beds.mean().round(2).to_dict(),
        "vacancy_over_15_in_2022": int((v22.vacancy_rate_pct > 15).sum()),
        "vacancy_over_15_2022_by_country": v22[v22.vacancy_rate_pct > 15].country_name.value_counts().head(5).to_dict(),
        "vacancy_over_15_in_2024": int((v24.vacancy_rate_pct > 15).sum()),
        "staff_per_1000_by_income_2024": v24.assign(s=v24.doctors_per_1000 + v24.nurses_per_1000).groupby("income_group").s.mean().round(1).to_dict(),
        "vacancy_2018_2022_2024": [round(w[w.survey_year == y].vacancy_rate_pct.mean(), 2) for y in (2018, 2022, 2024)],
    }


def main():
    r = run()
    (ARTIFACTS / "supply_summary.json").write_text(json.dumps(r, indent=1))
    print(json.dumps(r))


if __name__ == "__main__":
    main()
