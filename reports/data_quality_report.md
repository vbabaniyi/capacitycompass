# Data quality and forensics (Mission 2)

Reproduce: `python -m healthtrack.forensics` and `python -m healthtrack.forensics_probes`. Tests: `tests/test_data.py`.
Raw files are read-only; SHA-256 hashes are in `artifacts/dataset_manifest.json`.

## Verdict
**No data errors were detected.** The dataset is clean by construction. The quality risks are about *interpretation*,
not records: crude rates, unequal coverage, country-driven metrics, and simulation design choices.

## Integrity checks (all executed, all pass)
| Check | Result |
|---|---|
| Row counts vs dictionary (32 / 28 / 212 / 5,936 / 1,484) | Match |
| Nulls, duplicate rows | 0 in every table |
| Primary keys unique; natural keys (system×date, system×survey_year) unique | Yes |
| Orphan foreign keys (system, country, date) | 0 |
| Fact `country_id` vs `health_system.country_id` | 0 mismatches |
| Workforce `date_id` = Q4 of `survey_year` | 0 violations |
| Panel balance | 28 quarters and 7 survey years for every region |
| Region populations sum to country population | Max diff 0.001 M |
| Physically impossible values (e.g. % outside 0–100) | 0 |

## Outliers
Peer-based test: residual after removing each country-quarter mean and each region's persistent offset, tested on
both raw and log scales; |robust z| > 5 flagged. Metrics with level-proportional noise (beds, spend, LOS, waits) flag
spuriously on the raw scale in high-level countries (Japan, Korea, USA); cancer incidence flags spuriously on the log
scale at low levels (84 flags in low/lower-middle income) because its noise is additive.
On the matching scale: **2 borderline flags in ~77,000 cells** (cardiovascular SWE-R04 2023 Q3, z = 5.2; cancer JPN-R03
2018 Q3, z = 5.0). The largest residuals (|z| ≈ 4–5) are what Gaussian noise alone would produce over 5,936 rows. Nothing is removed.

Notable but genuine: FRA-R05 elective wait 45.2 wk in 2021 Q1 is a sustained trajectory (41–45 wk for four
quarters), and all French regions roughly tripled their waits (e.g. 12.1 → 45.2, 9.3 → 25.4).

## Simulation artefacts (true by construction, therefore NOT insights)
| Artefact | Evidence | Consequence |
|---|---|---|
| `area_type` has no gradient | ICU, waits, ED and LOS means differ by at most 1.0 unit across types; dictionary confirms | Do not report urban/rural findings |
| No seasonality | Pre-pandemic ICU quarter means 71.9–73.0 | No winter-pressure analysis |
| Noise is multiplicative for level metrics | Raw-scale outliers vanish on log scale | Compare shocks/recovery as ratios to baseline |
| LOS and readmissions have no pandemic response | Yearly mean LOS 7.31–7.35; readmission 13.1–13.4 every quarter | These are structural (efficiency) metrics, not shock metrics |
| Population split by area type | Region populations are a fixed share | Region size is not an outcome driver (corr pop vs wait = 0.08) |
| Some values centred on real published figures | Dictionary | Cross-country levels look real; must still say "In this scenario" |

## Interpretation risks (data limitations inventory)
1. **Crude rates** (mortality, cardiovascular, cancer, excess mortality) are not age-standardised: no like-for-like country ranking.
2. **"Recorded" cancer incidence**: high-income 676 vs low-income 72 per 100k (region means). Largely detection and age structure, not disease burden.
3. **Coverage skew**: 75% of regions are high-income (20% of population). Unweighted averages over-represent high-income systems.
4. **Single-country WHO regions**: Eastern Mediterranean = Egypt, South-East Asia = India.
5. **Country-level metrics dominate**: beds, LOS, spend, staffing are 97–98% between-country. A regional board cannot move them through regional action; within-country benchmarks are the actionable comparison.
6. **beds × LOS confound**: pooled r = 0.88, within high-income countries r = 0.90 (Japan/Korea ~12–13 beds and 16–18 days). A cross-country LOS benchmark would locate most "releasable bed-days" in two countries' structural model of care.
7. **Workforce survey is annual and noisier** (split-half r: vacancy 0.56, burnout 0.73). Use multi-year averages.
8. **2020 Q1** is labelled Pre-Pandemic but shows onset; baselines use 2018 Q1–2019 Q4.
9. **2024 excess mortality** values are estimates (dictionary). Excess mortality can be negative (min −15.5).
10. **Missing README** with reference sources and licence; cannot verify which published figures were used.
11. **No supply, waste, procurement or emissions data**: SDG 12 themes can only be proxied (brief §6).

## Leakage and circularity register
| Risk | Where it would bite | Guard |
|---|---|---|
| Index circularity | "Explaining" the strain index with its own components (e.g. vacancy) | Drivers analysis excludes a variable from the index it explains, or reports it as a component, not a driver |
| Classification circularity | Recovery label built from post-period waits, then "explained" by post-period waits | Explain recovery only with pre-period or independent variables |
| Survey timing | Q4 workforce survey used to explain Q1–Q3 of the same year | Align workforce year t with performance year t+1, or use annual means and state it |
| Pseudo-replication | Treating 212 regions as independent in tests | Cluster by country (32 clusters) |

## Analytical eligibility
| Use | Eligible? |
|---|---|
| Phase contrasts, trends, rankings within country | Yes |
| Cross-country comparison on non-crude ops metrics | Yes, with "In this scenario" |
| Cross-country ranking on crude disease/mortality rates | No |
| Urban/rural or seasonal analysis | No (artefact) |
| Causal claims | No (brief RULE) |

## Transformation ledger
Raw data unchanged (read-only, hashes in manifest). Built by `python -m healthtrack.prep`; tested in `tests/test_prep.py`.

| Step | Output | Transformation | Rows |
|---|---|---|---|
| T1 | `panel.parquet` | Performance joined to health_system (minus its country_id), country (via fact country_id), date; all many-to-one | 5,936 |
| T2 | `panel.parquet` | `wf_*` = same-year survey (Q4 fieldwork; measured after Q1-Q3); `wf_prev_*` = previous-year survey (null for 2018, 848 rows) | 5,936 |
| T3 | `panel.parquet` | `period` = baseline (2018-19) / latest (2024) / other; `total_beds` = beds_per_1000 × population_thousands | 5,936 |
| T4 | `workforce.parquet` | Workforce joined to dimensions | 1,484 |
| T5 | `regions.parquet` | Per-region means for base (2018-19), acute, recovery, post phases and 2024; workforce base, peak (2021-22), 2024 | 212 |

No values imputed, winsorised or removed.
