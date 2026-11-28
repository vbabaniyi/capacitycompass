# Dataset intelligence (Mission 1)

Machine-readable version: `artifacts/dataset_manifest.json` (built by `python -m healthtrack.manifest`).
All numbers below were produced by `healthtrack.forensics` and `healthtrack.forensics_probes` (outputs in
`artifacts/forensics.json`, `artifacts/forensics_probes.json`).

## What the data is
- **Synthetic** panel: 212 fictional regions in 32 real countries, 2018 Q1 to 2024 Q4 (28 quarters). Country
  attributes are real; every performance, workforce and spend value is simulated.
- Star schema, 5 tables, all joins many-to-one, 0 orphans, 0 nulls, 0 duplicates.
- Two grains: region × quarter (5,936 rows, 13 metrics) and region × survey year (1,484 rows, 5 workforce metrics;
  fieldwork in Q4, `date_id` always Q4 of `survey_year`, verified).
- Structure: balanced hierarchical panel (region within country) with a common shock (pandemic phases).

## Where the variation lives (variance decomposition, share of total variance)
| Metric | Between countries | Region within country | Within region over time | Reading |
|---|---|---|---|---|
| beds_per_1000 | 98% | 2% | 0% | Country trait; slow decline (3.86 → 3.64, −6%, 2018→2024) |
| avg_length_of_stay_days | 97% | 2% | 1% | Country trait; **flat through the pandemic** (7.32 → 7.31) |
| health_spend_per_capita_usd | 98% | 0% | 2% | Country trait; +23% nominal 2018→2024 |
| icu_occupancy_pct | 46% | 7% | 47% | Shock-driven |
| ed_4hr_pct | 45% | 6% | 49% | Shock-driven |
| elective_wait_weeks | 38% | 7% | 54% | Shock-driven |
| readmission_30d_pct | 17% | **49%** | 34% | **Regional trait**: the one ops metric where regions differ most within a country |
| vacancy_rate_pct | 37% | 17% | 46% | Mixed |
| burnout_index | 14% | 16% | 70% | Mostly year-to-year |
| crude disease rates, doctors, nurses, intl recruit | 97–99% | ~1–2% | ~1% | Country traits |

## Is region-level variation signal or noise? (split-half reliability)
Region offset from its country mean in 2018–19 vs 2023–24:

| Metric | Region effect SD (within country) | Split-half r |
|---|---|---|
| ICU occupancy | 2.5 pts | 0.83 |
| ED 4-hr | 2.1 pts | 0.93 |
| Elective wait | 0.9 wk | 0.92 |
| Readmission 30d | 1.4 pts | 0.93 |
| LOS | 0.46 d | 0.94 |
| Vacancy rate | 1.3 pts | 0.56 |
| Burnout | 2.8 pts | 0.73 |

**Region differences within a country are persistent, so region rankings carry real signal.** Workforce metrics are
noisier (single annual survey), so they need multi-year averaging.

## Is the pandemic *shock* regional? (shock heterogeneity)
Region shock = Acute mean − Pre mean. Compare the within-country SD of shocks with the SD expected from quarterly
noise alone (noise SD × √(1/9 + 1/6)):

| Metric | Mean shock | Within-country SD | Expected from noise | Between-country SD |
|---|---|---|---|---|
| ICU occupancy | +9.5 pts | 1.34 | 1.56 | 4.69 |
| ED 4-hr | −3.7 pts | 0.98 | 0.91 | 1.04 |
| Elective wait | +6.0 wk | 0.89 | 0.43 | 2.99 |

**For ICU and ED, regions within a country absorbed the shock identically (within noise). Shock size is a
country-level phenomenon.** Only elective waits show real regional heterogeneity in the shock (2× noise). This
directly constrains Q2: a recovery classification must be read as "your country's trajectory plus your own
offset", and a per-region ICU/ED recovery label would partly classify noise.

## Shock timing (mean across 212 regions)
- ICU peak 2021 Q1 (84.4% vs 72.0% pre-pandemic mean); back to 72.0% by 2024 Q4.
- **ED 4-hr improved first** (83.5% in 2020 Q2, vs ~81.2% pre), then fell to its **trough in 2022 Q3 (64.6%)**, in the
  *Recovery* phase. Worst quarter is in 2022 for 30 of 32 countries. 2024 Q4 = 72.2%, still 9 pts below pre-pandemic.
- Elective waits peak 2021 Q1 (17.1 wk vs 9.0); 2024 Q4 = 11.3 wk, still +25%.
- Respiratory peak 2021 Q1 (11.2% vs 8.85%); back to 8.80% by 2023 Q1.
- 2020 Q1 is labelled Pre-Pandemic but already shows onset (ICU 75.0%, waits 10.2). Baselines will use 2018 Q1–2019 Q4.
- No seasonality (by design; verified).

## Analytical paradigm (selected on evidence)
Descriptive and diagnostic panel analysis, transparent composite indexing (Q1), rule-based classification against
own baseline (Q2), efficiency frontier / residual benchmarking (Q3), within-country associations for drivers.
No prediction target is defined; supervised ML is not required and is out of scope per brief §10.
Causal inference: infeasible (synthetic data, no identification, brief RULE).

## Coverage and representativeness
- 160 of 212 regions (75%) are high-income but cover 981 M of ~4.9 B people (20%). India's 4 regions average ~360 M people each.
- **Decision:** "overall" figures are unweighted means over regions (each region is a decision unit), with
  population-weighted figures as a sensitivity check. Logged D009.

## Validation strategy
Rankings: stability under weight perturbation and across periods. Any association model: country-clustered
standard errors or grouped CV by country (regions in a country share a trajectory, so they are not independent).
