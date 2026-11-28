# Mission tracker

Deadline: 2026-11-29 ~04:30 local. Start: 2026-11-28 ~04:30. Hour plan from brief §10.
Status: TODO / IN PROGRESS / DONE / N/A. ★ = must-have deliverable (brief).

| # | Mission | Applies | Status | Acceptance criteria (evidence required) |
|---|---|---|---|---|
| 0 | Competition intelligence & environment | Yes | DONE | `reports/competition_brief.md` with VERIFIED/ASSUMED; raw data read-only + hashes; venv, git, config |
| 1 | Dataset intelligence & paradigm selection | Yes | DONE | `artifacts/dataset_manifest.json` + `reports/dataset_intelligence.md`; paradigm = descriptive/diagnostic + composite indices + rule classification; keys and join cardinalities checked by code |
| 2 | Data forensics & quality | Yes | DONE | `reports/data_quality_report.md` from executed checks: nulls, duplicates, ranges, join integrity, panel completeness, simulation artefacts |
| 3 | Research question discovery (★ lock story) | Yes | DONE (reviewed; 17 findings resolved, see review/m03_review_resolution.md) | `reports/research_strategy.md`: ≥10 candidates scored, flagship thesis tying Q1-Q3; differentiation matrix; scientific-critic review |
| 4 | Harmonisation & analytical prep | Yes | DONE | `data/processed/panel.parquet` (region×quarter with workforce aligned), tests for joins |
| 5 | Discovery EDA + ★ 14 required analyses | Yes | DONE | `reports/required_analyses.md`: all 14 items, each a number + footer chart in `reports/figures/` |
| 6 | Statistical investigation (drivers) | Yes | DONE (after M11; D022) | Associations with CIs (bootstrap/cluster-robust), within- vs between-region decomposition |
| 7 | Predictive baselines | Partial | DONE (linear vs mean baseline in drivers CV; D026) | Only if a drivers model is attempted: baseline vs model on grouped CV |
| 8 | ML benchmarking | N/A (brief) | N/A | Brief §10: "extended ML benchmarking" skip. Optional drivers GBM vs linear only |
| 9 | Feature ablation | N/A (brief) | N/A | Brief §10: "extensive feature ablation" skip |
| 10 | Uncertainty & decision intelligence (★ SDG12 impact) | Yes | DONE | Bed-days released, readmissions above benchmark, low/central/high environmental ranges with cited factors |
| 11 | Differentiators (★ strain, recovery, efficiency) | Yes | DONE | Saved models in `artifacts/`; strain weight-robustness (rank stability); recovery classes; efficiency frontier |
| 12 | Robustness & responsible AI | Yes | DONE (critic: 18 findings resolved, review/m12_review_resolution.md) | Sensitivity of rankings to benchmarks/weights; crude-rate guards; scientific-critic review |
| 13 | Visualisation & storytelling | Yes | DONE (analytical_report.md; signature chart S1) | Signature board view; every figure has footer (tested) |
| 14 | Streamlit app (★) | Yes | DONE (6 pages; AppTest 7 tests; agent API verified) | Overview, region explorer, strain/recovery/efficiency, impact; runs locally headless |
| 15 | Integration & deployment (★) | Yes | DONE locally (fresh clone: pipeline + 33 tests pass, outputs identical); public deploy = user action | App smoke test passes; deploy instructions; public URL needs user's GitHub/Streamlit account |
| 16 | Adversarial review (★) | Yes | DONE (2 reviewers incl. second model; 25 findings resolved/answered: review/m16_review_resolution.md) | Evidence packet; scientific-critic review; resolution ledger |
| 17 | Presentation (★) | Yes | DONE (12-slide PDF, script ~8.5 min, judges Q&A, demo guide) | 12-slide PDF, script 8-9 min, judges' Q&A sheet |
| 18 | Final improvements | Yes | DONE (owned vs ambition impact; placebo; staff efficiency; cache fix) | Improvement register |
| 19 | Submission verification (★) | Yes | DONE locally (full pipeline from code, 35 tests, numbers spot-checked); remaining = user actions in SUBMISSION_CHECKLIST.md | Fresh-clone pipeline + tests pass; README; checklist |

## Not applicable (with justification)
- Causal inference designs, survival analysis: synthetic data, no identification; brief §10 says skip.
- Extended ML benchmarking (M8) and extensive feature ablation (M9): brief §10 says skip.

## User-only actions
- Create public GitHub repo and push; deploy on Streamlit Community Cloud; record demo video (< 10 MB).

## Flagship (locked M3, after 2 review rounds): "Separate what you share from what you own"
Throughput not recovered: ED below baseline in 0/32 countries recovered (-5.8 to -16.1 pts); ICU near baseline. 2024 levels: regional share of between-region spread ED 13%, waits 14%, ICU 14%, LOS 3%, readmissions 91% (nested variance components, bootstrap CIs). Recovery gap since 2019 is national by scenario design (context). Board: read gauges vs national peers; act where region is outside peers beyond noise; readmission target vs national best quartile; bed-days only as an assumption-labelled scenario.

## Carry-forward findings from Missions 1-2 (shape Mission 3)
- Region effects within country are persistent (split-half r 0.83-0.94): within-country rankings are signal.
- ICU/ED shock size does not vary by region beyond noise; only elective waits do. Q2 must account for this.
- ED trough is 2022 Q3 (Recovery phase), not Acute; ED improved in 2020 Q2. Still -9 pts in 2024 Q4.
- LOS and readmissions do not respond to the pandemic: structural efficiency metrics. Readmission is the most regional metric (49% of variance).
- Beds, LOS, spend, staffing are ~97-98% country-level; within-country benchmarks are what a regional board can act on.

## Mission 5 results worth carrying into the story
- UK: waits ×1.99 of own 2019 in 2024 (EU ×1.29), the furthest of 32 countries; spend ×0.86 of EU; vacancy above EU all 7 years (12.9% vs 7.8%); smallest post-2022 burnout fall of 19 high-income countries.
- Nordics + Germany: all five within 5% of 2019 waits by 2024 Q4 (national variation in recovery is large; links to flagship).
- ED trough 2022 Q3 (64.6%); respiratory back to 2018-19 level from 2023 Q1; burnout peak 2022 in all 32 countries.

## Missions 6 and 11 results
- Strain: 87% between countries; 5 robust-high regions (GBR-R05, BRA-R01, BRA-R04, ETH-R01, UGA-R03), 4 robust-low; ranks weight-sensitive (tiers only).
- Recovery: % of lost ground recovered: ED median 40% (24-54%), waits 52%, ICU ~100%. Throughput: 196 Not recovered, 16 Partial, 0 Recovered; 117/212 labels stable across threshold grid.
- Efficiency: outcome vs spend flat overall (slope 0.03, CI -0.04..0.10); within high-income r=0.55; worst for spend Korea/Japan (LOS-driven).
- Drivers: only between-country spend/staff vs strain survives FDR (-0.76 SD each). Within country nothing; burnout link was vacancy circularity (D027). Recovery unpredictable (OOF R2 < 0). GBM adds no value (D026).

## Mission 10 results
- Typical gapped region: closing gap to national best quartile releases 4.0% of occupied bed-days (p10-p90 0.5-11.8%); vs median 2.6%. Readmission lever 14.5% of bed-days; LOS lever the rest.
- GBR-R07 example: readm 15.1% vs 12.2%, LOS 7.28 vs 6.77 -> ~349k bed-days/yr (203k-392k), ~1,190 beds; ~48k extra admissions if refilled; 13.2k-43.6k tCO2e if not.
- Water/energy not estimated (no verifiable source).

## Mission 12 revisions (after independent review)
- Impact: pooled benchmark; typical region 4.95% of bed-days (country-mean benchmark 1.22%); LOS 84%. GBR-R10 (median UK): ~296k bed-days, ~44k admissions, ~GBP 102m capacity value (23-115m); carbon only if beds closed.
- Drivers: 0/32 survive FDR after income adjustment; burnout circularity in pipeline.
- Efficiency: country level within income group, LOS-free: spend +0.58 [-0.04, 1.20]; best NZ/Finland/Sweden; worst France/Italy/Brazil.
- Strain: 5 robust-high (3-7 by cut-off); noise intervals 18 vs weight 93; PC1 41%, ICU opposes others.
- Readmission regional share population-weighted raw 42% (unweighted 78%); still highest.

## Mission 16 revisions
- Impact: owned case (90 regions own a gap; median 4.5%) vs ambition (5.0% typical). Example GBR-R07: ~210k bed-days, ~710 beds, ~30k admissions, ~GBP 72m.
- Placebo: shuffled countries -> ~98% regional: national structure is real.
- Q3: spend +0.58 [-0.04,1.20], staff +0.68 [-0.10,1.46]; clearly best Finland/NZ; worst Brazil/France/South Korea.
- Waits recovery by country 9/7/16. Tests: confirmatory 0/32; exploratory 5/35.
