# Competition brief: extracted intake (Mission 0)

Source: `competition/Health Track.docx` ("Health Track: Combined Challenge Brief"), which itself merges the
organisers' CHALLENGE_BRIEF.docx and Guides.docx. The originals are not in this repo; the merged brief says
"If this brief ever conflicts with the original documents on a rule, the originals win."

Legend: **VERIFIED** = quoted or directly stated in the brief. **ASSUMED** = not in the brief; decided here and logged in `DECISIONS.md`.
Inside the brief, items tagged [RULE] are organiser requirements; [DECISION] are choices the brief's author made.

## Identity
| Item | Value | Status |
|---|---|---|
| Track | Track 1: Health. Healthcare Capacity, Supplies and Waste (SDG 12) | VERIFIED |
| Team | Snickers | VERIFIED (brief) |
| Participant | Victor Babaniyi (solo) | ASSUMED, confirmed by user 2026-11-28 |
| Deadline | 2026-11-29 ~04:30 local (24 h from start). "No late submissions. The portal locks at the deadline hour." | Duration VERIFIED; exact time confirmed by user |

## Objective (VERIFIED)
"How can a regional health authority serve more patients, keep essential capacity available, and cut avoidable
resource use and its environmental cost, based on how 212 health system regions in 32 countries absorbed and
recovered from the pandemic?"

- Role [RULE]: healthcare operations analyst advising a regional health authority.
- Audience [RULE]: a board that makes procurement, capacity and sustainability decisions.
- Standard [RULE]: "every finding needs a clear number behind it and a clear statement of how it was measured."

## Three core questions (VERIFIED)
| # | Question | Required output |
|---|---|---|
| Q1 | Which systems are under the most capacity strain? | Capacity strain index ranking every region, components visible |
| Q2 | Which systems recovered from the pandemic shock, and which did not? | Recovery classification per region vs its own pre-pandemic baseline |
| Q3 | Which systems deliver care most efficiently relative to spending and workforce? | Efficiency ranking or frontier: outcomes per dollar and per staff member |
Plus drivers: spending, vacancies, burnout, waits, LOS vs strain/recovery/efficiency. "Report associations as associations. This dataset cannot prove causes [RULE]."

## Required analyses [RULE] (all 14, each with a measured number; use "In this scenario" for country results)
A1 ICU occupancy Pre-Pandemic vs Acute, overall and by country. A2 ED 4-hr quarter by quarter, worst quarter.
A3 Respiratory illness through phases, whether/when it returned. B4 Elective waits 2019 vs 2021 overall and by
country; count countries that moved by a similar amount. B5 SWE/NOR/DNK/FIN/DEU waits after 2021 quarterly.
B6 UK waits vs own 2019 and vs EU, yearly. C7 UK vs EU spend per capita, whole-period and yearly.
D8 Burnout yearly, peak. D9 Vacancy vs burnout, every region-year, describe relationship. D10 UK vs EU vacancy.
D11 UK vs other high-income: burnout change after 2022. E12 Cardiovascular by WHO region. E13 Diabetes by WHO
region. E14 Cancer incidence high- vs low-income, explaining "recorded".

## Measurement traps [RULE]
- Crude (not age-standardised): mortality_per_1000, cardiovascular_prevalence_pct, cancer_incidence_per_100k, excess_mortality_per_100k. Do not rank countries on these like-for-like.
- diabetes_prevalence_pct is the only age-adjusted prevalence.
- "Recorded" = diagnosed and reported; low cancer incidence may reflect weak detection.
- Excess mortality can be negative; 2022-2024 centred on published estimates; 2024 are estimates.
- Null results are valid; state the cut used.

## SDG 12 proxies [DECISION in brief]
Dataset has no supply/inventory/waste/emissions columns. Use labelled proxies: capacity (strain index),
supply availability (beds, ICU headroom, staff, vacancies), wastage (excess LOS vs peer benchmark to bed-days
releasable; readmissions above benchmark), procurement (spend vs outcomes), environment (released bed-days ×
**cited** per-bed-day factors, low/central/high range; "Never invent a factor. If no source is found, present the
result in bed-days only.").

## Models [DECISION in brief]
Transparent weighted strain index with weight-robustness test; rule-based recovery classifier vs own baseline
(optional trajectory clustering); simple efficiency frontier or regression residuals; optional drivers model only
if it beats a simple baseline.

## Deliverables
| Deliverable | Requirement | Status |
|---|---|---|
| Analytical report | Exec summary 3-5 findings with numbers + 1 headline recommendation; detailed analysis with charts on capacity, supply, wastage/procurement, environment; method notes; recommendations with caveats | VERIFIED [RULE] |
| Chart footer | Every chart: "Synthetic data: simulated for the Health Track scenario. Not real health system performance." | VERIFIED (requirement RULE, wording DECISION) |
| Project proposal | Problem, objectives, solution, 1-2 pages | VERIFIED |
| Code | Notebook or scripts: cleaning, EDA, analysis, models | VERIFIED |
| Trained model(s) | Saved, with code to reproduce | VERIFIED |
| Dashboard | Streamlit app deployed at a public URL | VERIFIED |
| Impact assessment | Bed-days released, readmissions avoided, spend and environmental ranges | VERIFIED |
| Public GitHub repo | Code, data, README with deploy/run. All deliverables publicly accessible | VERIFIED [RULE] |
| Dataset | Raw and processed data in the repo (fictional, safe to publish) | VERIFIED |
| Pitch deck | Single PDF, max 12 slides, name and team on title slide | VERIFIED [RULE] |
| Demo video | < 10 MB, MP4/MOV/MKV (participant records it) | VERIFIED [RULE] |

## Judging (VERIFIED criteria; **weights not given** → provisional equal weights, ASSUMED)
Day 1 submission: Problem relevance & understanding; Innovation & creativity; Technical implementation;
Impact & scalability; User experience & product design; Presentation & pitch.
Day 2 live, 10 minutes [RULE]: Understanding of the case study; Eloquence; Time management (aim 8-9 min);
Answering questions with conviction; Quality of insights and recommendations.

## Evaluation metric
No leaderboard or predictive metric. Judged submission. (VERIFIED by absence: no metric stated.)

## Data-use restrictions
Data is fictional; publishing it in the repo is required. External data: only cited published per-bed-day
environmental/cost factors (section 6). No other external data (ASSUMED, conservative).

## Brief vs Master Mission conflicts (brief wins; logged in DECISIONS.md)
1. Rubric: brief's 6+5 criteria replace the Master Mission's seven.
2. Scope: brief says skip/mark N/A causal designs, survival, extended ML benchmarking, extensive feature ablation.
3. Time: 24 h, so missions are compressed per the brief's hour plan.

## Data discrepancies vs brief/dictionary
- File is `fact_health_performance.csv`; dictionary says `health_performance.csv`. Same table.
- Dictionary refers to a README.md (excess-mortality and reference sources, licence) that is not in `data/raw/`.
