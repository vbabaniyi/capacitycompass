"""Mission 1: machine-readable dataset intelligence manifest, built from executed forensics outputs."""
from __future__ import annotations

import hashlib
import json

from .config import ARTIFACTS, CRUDE_METRICS, PERF_METRICS, RAW, RAW_FILES, WF_METRICS
from . import forensics, forensics_probes


def sha256(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def build() -> dict:
    f = forensics.run()
    p = forensics_probes.run()
    vd = f["structure"]["variance_decomposition_perf"] | f["structure"]["variance_decomposition_wf"]
    np_ = p["noise_and_persistence"]
    return {
        "domain": "Healthcare operations; regional health authority capacity, recovery, efficiency (SDG 12 lens)",
        "provenance": {
            "nature": "SYNTHETIC. Real country attributes (WHO region, income group, OECD/EU, population); all "
                      "performance, workforce and spend values simulated, some centred on published country figures.",
            "files": {k: {"file": v, "sha256": sha256(RAW / v), "rows": f["tables"][k]["rows"]} for k, v in RAW_FILES.items()},
            "missing_reference": "DATA_DICTIONARY refers to README.md (sources, licence); not supplied.",
        },
        "format": "5 CSV, UTF-8 BOM, star schema; ~0.6 MB total",
        "structure_type": ["balanced panel (region x quarter, 212 x 28)", "annual panel (region x survey year, 212 x 7)",
                           "hierarchical: region within country (4, 8 or 12 regions per country)",
                           "interrupted time series around a common shock (pandemic phases)"],
        "observation_units": {"performance": "region-quarter", "workforce": "region-survey-year (Q4 fieldwork)"},
        "keys": {"performance": ["perf_id", "natural: system_id+date_id"],
                 "workforce": ["workforce_id", "natural: system_id+survey_year"],
                 "joins": "facts -> health_system (system_id), country (country_id, from FACT row), date (date_id); all many-to-one, 0 orphans, 0 country mismatches"},
        "variables": {
            "capacity_supply": ["beds_per_1000", "icu_occupancy_pct", "doctors_per_1000", "nurses_per_1000", "vacancy_rate_pct"],
            "access_flow": ["ed_4hr_pct", "elective_wait_weeks"],
            "efficiency_wastage_proxies": ["avg_length_of_stay_days", "readmission_30d_pct"],
            "spend": ["health_spend_per_capita_usd"],
            "workforce_wellbeing": ["burnout_index", "international_recruit_pct"],
            "population_health_context": ["cardiovascular_prevalence_pct", "diabetes_prevalence_pct",
                                          "cancer_incidence_per_100k", "respiratory_illness_pct",
                                          "mortality_per_1000", "excess_mortality_per_100k"],
            "crude_not_comparable_across_countries": CRUDE_METRICS,
            "grouping": ["country", "who_region", "income_group", "is_eu_member", "is_oecd_member", "healthcare_model", "area_type"],
            "weights": ["population_thousands"],
        },
        "time": {"start": "2018 Q1", "end": "2024 Q4", "quarters": 28,
                 "phases": {"Pre-Pandemic": "2018Q1-2020Q1 (9q)", "Acute Pandemic": "2020Q2-2021Q3 (6q)",
                            "Recovery": "2021Q4-2022Q4 (5q)", "Post-Pandemic": "2023Q1-2024Q4 (8q)"},
                 "seasonality": "none by design (verified: pre-pandemic ICU quarter means within 1 pt)",
                 "note": "2020 Q1 labelled Pre-Pandemic but already shows shock onset (ICU +3 pts)"},
        "missingness": "none (0 nulls in all tables)",
        "variance_decomposition": vd,
        "region_signal_reliability": np_,
        "shock_heterogeneity": p["shock_heterogeneity"],
        "target_variables": "No prediction target given; brief asks for indices, classification and frontier (unsupervised/descriptive).",
        "sensitive_attributes": "None at person level; regions fictional. Country-level attributes are public.",
        "leakage_risks": ["Composite indices built from the same metrics they are later 'explained' by (circularity)",
                          "Recovery classified on post-period values then 'predicted' by post-period workforce",
                          "Using workforce Q4 survey to explain Q1-Q3 of the same year (timing)"],
        "validation_strategy": "Rankings: weight-perturbation and split-half (period) stability. Any model: grouped CV by country (regions within a country are not independent).",
        "feasible_methods": ["descriptive panel summaries with phase contrasts", "composite index with sensitivity",
                             "rule-based classification vs own baseline", "DEA/regression-residual efficiency",
                             "within-country (fixed-effects) association", "bootstrap by country for CIs"],
        "infeasible_methods": ["causal inference (synthetic, no identification; brief RULE)", "survival",
                               "seasonal models (no seasonality)", "area_type gradients (none by design)",
                               "cross-country ranking on crude rates"],
        "stakeholders": ["regional health authority board (procurement, capacity, sustainability)", "operations directors",
                         "workforce/HR leads", "sustainability officers"],
        "decision_problems": ["where to add or release capacity", "which regions need recovery support",
                              "which regions spend more for worse outcomes", "how much bed capacity excess LOS ties up"],
        "competition_constraints": "24 h; judged; associations only; chart footer on every chart; cite environmental factors.",
    }


def main():
    m = build()
    (ARTIFACTS / "dataset_manifest.json").write_text(json.dumps(m, indent=2, default=str))
    print("wrote artifacts/dataset_manifest.json", len(json.dumps(m)), "chars")


if __name__ == "__main__":
    main()
