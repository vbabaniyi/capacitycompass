# Mission 12: scientific-critic review and resolution ledger

Reviewer: fresh `scientific-critic` instance (had not seen Missions 3–11 being produced); read only
`review/evidence_packet/m12/` and the brief. 18 findings (2 critical, 10 major, 6 minor).

| # | Sev. | Finding (condensed) | Resolution | Evidence |
|---|---|---|---|---|
| 1 | Critical | Carbon factors are average footprints; "not refilled" implies closing ~1,200 beds in a strained region | **Accepted.** Capacity and patients served lead; carbon shown only as "if the equivalent of ~N beds were taken out of use"; relabelled "three published settings" | `impact_assessment.md` |
| 2 | Critical | Brief-required spend range missing | **Accepted.** Cited costs found and read: UK £346 / excess bed day (NHS reference costs 2017/18, marginal); US USD 3,297 / adjusted inpatient day (AHA via KFF, 2024, full average). Spend estimated for UK and US regions only; elsewhere bed-days only, stated | `environmental_factors.yaml` → `cost_per_bed_day` |
| 3 | Major | Worked example cherry-picked (largest gap) | **Accepted.** Example = median UK region (GBR-R10); largest shown only for comparison | `impact_summary.json` |
| 4 | Major | Best-quartile benchmark depends on regions per country; definitional counts | **Accepted.** Benchmark = country mean + pooled 25th-percentile offset (4/8/12-region countries 6.3/5.3/6.0%); definitional counts dropped; occupancy invariance described as algebra | `impact.py::benchmarks` |
| 5 | Major | LOS supplies most bed-days, no case mix; small double count | **Accepted.** Narrative leads with LOS (84%) + case-mix caveat; levers combined as OBD × [1 − (1 − g) L_b / L] (tested: combined ≤ sum of separate levers) | `tests/test_impact.py` |
| 6 | Minor | Shrinkage noise estimate includes 2023→24 trend; overstated as winner's-curse fix | Partly accepted. Wording now "so a lucky quarter does not set the benchmark"; the pooled benchmark addresses the order-statistic bias. Detrending not done (trend within 2023–24 is small for LOS/readmission, which show no time pattern: Mission 2) | `impact.py` docstring |
| 7 | Minor | Hazardous waste per bed vs per occupied bed-day; income mismatch; carbon trio not a distribution | **Accepted.** ÷ occupancy; factor chosen by income group; carbon relabelled | `impact.py::environmental` |
| 8 | Major | "Tiers robust" contradicted | **Accepted.** Rewritten: only 5 robust-high; 3 / 5 / 7 at cut-off −5 / 0 / +5 | `robustness_responsible_ai.md` H6b |
| 9 | Major | Rank intervals cover weights only; stability inflated by country effects | **Accepted.** Noise bootstrap (median 90% interval 18 places vs 93 for weights); within-country peer-strain 2023 vs 2024 Spearman 0.55 reported | `models_summary.json` → `checks_m12` |
| 10 | Major | Index sums conflicting components; beds structural | **Accepted (reported, components kept as the brief specifies them).** PC1 41%, ICU loads −0.43; without beds Spearman 0.93; ICU direction justified by the brief's definition | same |
| 11 | Minor | 87% strain share used a raw estimator | **Accepted.** Nested estimator: 86% national | same |
| 12 | Major | Recovery classifier uniform by design; grid effectively 1-D | **Accepted.** Per-gauge labels primary (waits 53/63/96 discriminates); continuous share primary; grid described honestly; design note added | `models_summary.json` → `Q2_recovery` |
| 13 | Major | Region-level frontier ranks spend noise; LOS structural; nominal USD | **Accepted.** Rebuilt at 32-country level, within income group, LOS-free primary, frontier membership bootstrapped (7 robust); region-level kept only as superseded; within-country efficiency read from readmission/LOS vs peers | `country_efficiency.parquet` |
| 14 | Major | Burnout driver survives in packet; circularity untested; between-country unadjusted | **Accepted.** Circularity test now in the pipeline (vs vacancy-free strain −0.03 [−0.18, 0.12]); between-country models adjusted for income group: **0 of 32 survive FDR** | `drivers_associations.csv` |
| 15 | Minor | Weighting and noise correction changed together | **Accepted.** Weighting isolated on raw shares: readmissions 78% → 42%; ordering holds | `flagship_robustness.json` |
| 16 | Minor | Checks not backed by packet files | **Accepted.** Every row now names its evidence file; tolerances listed explicitly | `robustness_responsible_ai.md` |
| 17 | Minor | Fairness note overclaims | **Accepted.** Reworded: peer views do not judge across resources; global views do and are labelled | same |
| 18 | Minor | "Typical" computed on gapped regions only | **Accepted.** All statistics over all 212 regions | `impact_summary.json` → `all_212_regions` |
