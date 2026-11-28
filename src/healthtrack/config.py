"""Project-wide constants. Paths resolve from the repo root so code runs from any cwd and any OS."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
ARTIFACTS = ROOT / "artifacts"
REPORTS = ROOT / "reports"
FIGURES = REPORTS / "figures"

FOOTER = "Synthetic data: simulated for the Health Track scenario. Not real health system performance."

PHASES = ["Pre-Pandemic", "Acute Pandemic", "Recovery", "Post-Pandemic"]

RAW_FILES = {
    "country": "country.csv",
    "date": "date.csv",
    "health_system": "health_system.csv",
    "performance": "fact_health_performance.csv",
    "workforce": "workforce.csv",
}

EXPECTED_ROWS = {"country": 32, "date": 28, "health_system": 212, "performance": 5936, "workforce": 1484}

PERF_METRICS = [
    "beds_per_1000", "icu_occupancy_pct", "ed_4hr_pct", "elective_wait_weeks",
    "excess_mortality_per_100k", "mortality_per_1000", "readmission_30d_pct",
    "avg_length_of_stay_days", "cardiovascular_prevalence_pct", "diabetes_prevalence_pct",
    "cancer_incidence_per_100k", "respiratory_illness_pct", "health_spend_per_capita_usd",
]
WF_METRICS = ["doctors_per_1000", "nurses_per_1000", "vacancy_rate_pct", "burnout_index",
              "international_recruit_pct"]

# Crude (not age-standardised) measures: never rank countries on these like-for-like (brief RULE).
CRUDE_METRICS = ["mortality_per_1000", "cardiovascular_prevalence_pct", "cancer_incidence_per_100k",
                 "excess_mortality_per_100k"]
