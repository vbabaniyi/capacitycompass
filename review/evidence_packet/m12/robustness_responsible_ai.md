# Robustness, sensitivity and responsible use (Mission 12)

Every headline claim, the checks it has been through, and how fragile it is. Evidence files are in `artifacts/`.
All results are *in this scenario* (synthetic data).

## Fragility table
| # | Headline claim | Checks run | Result | Verdict |
|---|---|---|---|---|
| H1 | ED 4-hr performance is below its 2018–19 level in all 32 countries in 2024 | 27-cell threshold grid (±2/3/5 pts); country-bootstrap CI; population weighting | 0/32 recovered at every threshold; mean gap −9.7 pts [−10.5, −8.9]; pop-weighted −12.0 | **Robust** |
| H2 | ICU occupancy (demand) is back near baseline | Same grid; two-sided test (critic fix) | 24–32/32 countries depending on tolerance (±1 to ±3 pts); mean −0.2 [−0.4, 0.03] | Robust in direction; count depends on tolerance |
| H3 | For ED, waits and ICU, ~86–87% of the between-region spread in 2024 levels is national | Nested variance components, unbiased in 200 simulations; country bootstrap; 2022/2023/2024 | Regional share ED 12–13%, waits 11–14%, ICU 11–14% across years; CIs exclude 0 | **Robust** (region-weighted); population-weighted raw share for ED is ~24% |
| H4 | Readmissions are the most regional metric (91% regional) | Same; years; population weighting | 81–91% across years [CI 81–100% in 2024]; **population-weighted raw share ~42%** | Ordering robust; **magnitude depends on weighting** |
| H5 | The recovery gap since 2019 is national | Same estimator on gaps | ED gap regional share 2% [0, 11]; waits 0% | Robust, **but true by scenario design** (shocks applied per country): context, not a finding |
| H6 | Strain is mostly national (87% between countries); 5 regions are robustly high-strain | 2,000 Dirichlet weightings; leave-one-component-out; 2023 vs 2024 | Median Spearman 0.87 (p05 0.62); LOO 0.91–0.94; year-to-year 0.92; median 90% rank interval 93 places | Tiers robust; **exact ranks fragile** (presented as tiers) |
| H7 | No region has recovered throughput; ED median 40% of lost ground recovered | 9-cell grid (noise k × partial share) | 0 Recovered in every cell; Partial 0–95 depending on threshold; 117/212 labels stable | "Not recovered" robust; **Partial/Not boundary fragile** (continuous % shown instead) |
| H8 | Shorter-stay regions do not have higher readmissions | Within country, clustered CI | +0.13 pts per SD LOS [−0.06, 0.31] | Association bounded; not a causal "no trade-off" |
| H9 | No measured within-country driver of strain, recovery or efficiency | 32 tests, FDR; circularity checks; grouped-CV GBM vs linear | Only between-country spend/staff gradient survives; burnout link was vacancy circularity; recovery OOF R² < 0 | Robust null (exploratory) |
| H10 | ~4% of occupied bed-days releasable in a typical region | Benchmark (median vs best quartile), occupancy 70–90%, shrinkage | 4.0% (best quartile) vs 2.6% (median); share invariant to occupancy; shrinkage −0.35 pts | Order of magnitude robust; **depends on benchmark choice** |
| H11 | GBR-R07 example: ~349k bed-days/yr | Occupancy and benchmark range | 203k–392k | Scenario estimate with stated assumptions |
| H12 | Carbon if not refilled: 13–44k tCO2e/yr for GBR-R07 | Three cited factors | Single-setting factors applied to fictional regions | Order of magnitude only |

## What could change a conclusion (and what would resolve it)
- **Weighting regions vs people** (H3, H4): a population-weighted board view would make readmissions look less regional. Both are shown; a board serving people rather than regions should read the weighted figure.
- **Benchmark choice** (H10): national median vs best quartile changes releasable bed-days by ~1.5×. Resolved only by a board decision on ambition, so both are shown.
- **Occupancy, admissions, readmission LOS** (H10–H12): not in the data; real admissions data would replace the assumption.
- **Generator design** (H3–H5): every variance share describes how this synthetic scenario was built. The method transfers; the numbers do not.

## Responsible use
| Risk | Where | Mitigation in the product |
|---|---|---|
| Ranking regions on noise | Strain and efficiency ranks | Robust tiers only; rank intervals shown; within-noise differences flagged |
| Penalising poorer systems structurally | Strain index includes bed supply; low-income regions rank high | National-peer view alongside the global view; income group always shown; strain is not a performance score |
| Causal misreading | Drivers, LOS–readmission, spend | "Associated with" wording throughout; brief rule; CIs; no "if you do X, Y happens" |
| Crude-rate comparisons | Mortality, cardiovascular, cancer, excess mortality | Never ranked across countries; footnoted; diabetes the only age-adjusted measure |
| "Recorded" cancer read as disease burden | E14 | Explicit detection caveat |
| Proxy mistaken for measured waste or emissions | Impact | Every output labelled ESTIMATE; capacity vs emissions framing; water/energy not estimated |
| Automated decisions | Whole product | Decision support for a board, not an allocation rule; human review of every flagged region |
| Privacy | Data | No person-level data; regions fictional; country attributes public |
| Synthetic data cited as real | Charts, slides | Mandatory footer on every chart (tested); "in this scenario" wording |

## Fairness note
No individual-level or protected-attribute data exists, so person-level fairness metrics do not apply. The relevant
equity risk is between systems. In this scenario the strain index ranks low-income regions highest (Uganda, Ethiopia
lead) partly because of bed supply. This is a real capacity shortage in the scenario, not a performance failure, and
the product says so. Benchmarking against national peers means a region is never judged against systems with very
different resources.
