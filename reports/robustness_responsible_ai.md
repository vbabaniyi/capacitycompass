# Robustness, sensitivity and responsible use (Mission 12, revised after independent review)

Every headline claim, the checks it has been through, and how fragile it is. Evidence files are in `artifacts/`
(named per row). All results are *in this scenario* (synthetic data). Independent review and resolutions:
`review/m12_review_resolution.md`.

## Fragility table
| # | Headline claim | Checks run (evidence file) | Result | Verdict |
|---|---|---|---|---|
| H1 | ED 4-hr performance is below its 2018–19 level in all 32 countries in 2024 | Tolerances ±2, ±3, ±5 pts; country bootstrap; population weighting (`strategy_checks.json` → `gauges`) | 0/32 recovered at every tolerance; mean gap −9.7 pts [−10.5, −8.9]; pop-weighted −12.0 | **Robust**. No region recovered ED; the gap is national by scenario design (H5) |
| H2 | ICU occupancy (demand) is back near baseline | Tolerances ±1/2/3 pts, two-sided (`strategy_checks.json`) | 24–32/32 countries; mean −0.2 [−0.4, 0.03] | Direction robust; count depends on tolerance |
| H3 | For ED, waits and ICU ~86–87% of the between-region spread in 2024 levels is national | Nested variance components, validated unbiased on 200 simulated panels (`strategy_checks.py::_nested_components`, simulation run logged in DECISIONS D021); country bootstrap CIs for 2024 (`variance_components.json`); point shares 2022/2023 (`flagship_robustness.json`) | Regional share ED 12–13%, waits 11–14%, ICU 11–14% (2022–24); 2024 CIs exclude 0. Placebo (regions shuffled across countries, 50 reps): ~98% regional for every gauge (`flagship_robustness.json`) | **Robust** for region-weighted shares; the values describe the synthetic generator, the method transfers |
| H4 | Readmissions are the most regional metric | Same; weighting isolated on raw shares (`flagship_robustness.json` → `raw_within_share_2024_weighting_isolated`) | Noise-corrected 91% [81, 100] (2024), 81–91% (2022–24). Raw: 78% unweighted vs **42% population-weighted** (ED 13% → 24%) | **Ordering robust** (highest of five metrics either way); **size depends on weighting** |
| H5 | The recovery gap since 2019 is national | Same estimator on gaps | ED 2% [0, 12]; waits 0% | True **by scenario design** (shocks applied per country): context, not a finding |
| H6 | Strain is mostly national | Nested estimator on the strain score (`models_summary.json` → `Q1_strain.checks_m12`) | 86% between countries, 14% regional | Robust |
| H6b | Region strain ranks | 2,000 weightings; noise bootstrap of 2024 quarters (500 reps); within-country 2023 vs 2024; PCA; without beds | Weight choice: median 90% rank interval **93 places**; measurement noise: **18 places**. Only **5 regions in the top quarter in ≥95% of weightings** (3 / 5 / 7 if the cut-off moves −5 / 0 / +5). Peer-adjusted strain 2023 vs 2024 Spearman 0.55. PC1 explains 41%; ICU loads against the others (−0.43). Without bed supply Spearman 0.93 | **Exact ranks are weight-dependent**; only the 5 robust-high regions are stable; within-country position is moderately stable year to year; the index is not one construct (components partly offset) |
| H7 | No region has recovered throughput | Per gauge (`models_summary.json` → `Q2_recovery`) | ED: 0 Recovered / 26 Partial / 186 Not; **waits: 53 / 63 / 96**; ICU: 207 / 5 / 0. Noise multiplier (1.5/2/3) changes nothing; the partial-share cut-off (0.4/0.5/0.6) moves ED Partial 95 → 26 → 0 | ED "not recovered" is uniform **by design**; waits recovery differs **between countries** (9 recovered / 7 partial / 16 not; the waits gap is 0% regional, so region counts repeat country membership); Partial/Not boundary fragile, so the continuous share is primary |
| H8 | Shorter-stay regions do not have higher readmissions | Within country, clustered CI (`strategy_checks.json`) | +0.13 pts per SD of LOS [−0.06, 0.31] | Bounded association, not "no trade-off" |
| H9 | No measured driver is associated with strain, recovery or efficiency | 32 tests, BH-FDR; between-country models adjusted for income group; burnout tested against a vacancy-free strain score; grouped-CV GBM vs linear (`drivers_associations.csv`, `drivers_summary.json`) | **Confirmatory family: 0 of 32 survive FDR** (exploratory family: 5 of 35, incl. shock size → waits gap, partly mechanical). Burnout vs full strain +0.36 [0.20, 0.51] (shown as a circularity demonstration); vs vacancy-free strain −0.03 [−0.18, 0.12]. Between-country spend −1.08 [−2.39, 0.23] after income adjustment. GBM not reliably better than linear (gains within fold-to-fold SD) | **Robust null** (exploratory, low power between countries, n = 32) |
| H10 | Efficiency for spend (between countries) | Country level, within income group, LOS-free outcome; frontier bootstrap (`models_summary.json` → `Q3_efficiency.country_level_primary`) | Spend +0.58 SD per log-USD [−0.04, 1.20]; staff +0.68 [−0.10, 1.46]; rank intervals: clearly best Finland, New Zealand; clearly worst Brazil, France, South Korea; ranks with vs without LOS Spearman 0.77 | Positive but **inconclusive**; nominal USD; lowest spender per group on frontier by construction (explains South Korea) |
| H11 | A typical region would release ~5% of occupied bed-days | Benchmark (pooled best quartile vs country mean); occupancy 70–90%; shrinkage; regions-per-country check (`impact_summary.json`) | Ambition case, median over all 212: 4.95% (best quartile) vs 1.22% (country mean). **Owned case: 90 regions own a gap; median 4.5% among them** (0 for the other 122). LOS 84% of bed-days | Order of magnitude robust; **benchmark and case change it several-fold**; LOS part may include case mix |
| H12 | GBR-R07 (UK region owning both gaps): ~210k bed-days, ~30k more admissions, ~£72m of capacity (owned case) | Owned vs ambition case; occupancy | Ambition case ~370k; occupancy scales linearly | Scenario estimate with stated assumptions |
| H13 | Carbon if that capacity were taken out of use: ~7.9k–26k tCO2e/yr for GBR-R07 | Published per-bed-day footprints (two of three secondary) | Average footprints; conditional on closing ~710 beds | Conditional order of magnitude only; not a headline for strained regions |

## What could change a conclusion (and what would resolve it)
- **Counting regions vs people** (H4): a board that serves people should read the population-weighted figure (42%).
- **Benchmark ambition** (H11): best quartile vs country mean changes releasable bed-days ~4×; a board decision.
- **Occupancy, admissions, case mix** (H11–H13): not in the data; real admissions and case-mix data would replace the assumptions.
- **Strain weights** (H6b): a board that weights ED more than ICU will see a different ordering; the app exposes the components.
- **Generator design** (H3–H5, H7): variance shares describe how this synthetic scenario was built; the method transfers, the numbers do not.

## Responsible use
| Risk | Where | Mitigation in the product |
|---|---|---|
| Ranking regions on weight choice | Strain ranks | Tiers and rank bands (weights and noise) shown; only 5 robust-high regions called out |
| Penalising poorer systems structurally | Strain includes bed supply; low-income regions rank high | National-peer view beside the global view; income group shown with every region; strain described as capacity, not performance |
| Causal misreading | Drivers, LOS–readmission, spend | "Associated with" wording; recommendation text tested for causal phrases (`tests/test_advice.py`) |
| Crude-rate comparisons | Mortality, cardiovascular, cancer, excess mortality | Never ranked across countries; footnoted; diabetes the only age-adjusted measure |
| "Recorded" cancer read as disease burden | E14 | Explicit detection caveat |
| Proxy mistaken for measured waste, cash or emissions | Impact | Every output labelled ESTIMATE; capacity first; cash and carbon shown as conditional |
| Automated decisions | Whole product | Decision support for a board; human review of every flagged region |
| Privacy | Data | No person-level data; regions fictional |
| Synthetic data cited as real | Charts, slides | Mandatory footer on every chart, enforced in `charts.finish()` and tested (`tests/test_figures.py`) |

## Fairness note
No individual-level or protected-attribute data exists, so person-level fairness metrics do not apply. The equity risk
is between systems. The strain index ranks low-income regions highest (Uganda, Ethiopia) partly because of bed supply:
a capacity shortage in the scenario, not a performance failure. **The national-peer views (own-vs-shared split,
readmission and LOS benchmarks) do not judge a region against systems with very different resources; the global views
(strain rank, country efficiency frontier) do**, and are labelled as such.
