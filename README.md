# Health Track: what your region owns

**Healthcare Capacity, Supplies and Waste (SDG 12) · Team Snickers · Victor Babaniyi**

> **Synthetic data.** Every performance, workforce and spending figure in this project is simulated for the Health Track
> scenario. It is not real health system performance. All results are *in this scenario*; associations, not causes.

- **Live app:** `<add your Streamlit Community Cloud URL here>`
- **Run locally:** `streamlit run app/Home.py` (see [How to run](#how-to-run))

---

## Project proposal

### Problem
A regional health authority board has to decide where to spend scarce capacity, money and staff time after the pandemic.
It sees a dashboard of gauges (ED 4-hour performance, elective waits, ICU occupancy, readmissions, length of stay) and
league tables against other systems. What it cannot see is **which part of each gap is its own to fix and which part
it shares with its whole country**. Without that, boards fund regional catch-up programmes for problems that are
national, and overlook problems that really are theirs. Behind the SDG 12 question (*serve more patients, keep
capacity available, cut avoidable resource use*) is the same issue: avoidable bed use is only actionable where the
region, not the country, owns the gap.

### Objectives
Answer the brief's three questions for all 212 regions in 32 countries (2018–2024), each with a number and a stated method:
1. **Q1 Strain:** which systems are under the most capacity strain?
2. **Q2 Recovery:** which recovered from the pandemic shock against their own pre-pandemic baseline?
3. **Q3 Efficiency:** which deliver care most efficiently for their spending and workforce?

Then: what links spending, workforce pressure, waits and length of stay to these, and what a board can release in
bed-days, patients, money and environmental impact.

### Proposed solution
1. **An own-vs-shared decomposition** of every gauge into the part shared with the region's country and the part the
   region owns, with noise removed (nested variance components, validated on simulated data, bootstrap CIs).
2. **Three transparent board models:** a strain index (weights shown, tested under 2,000 weightings), a per-gauge recovery
   classification against each region's own 2018–19 baseline, and outcomes per dollar and per staff member within income groups.
3. **An SDG 12 impact estimate:** bed-days released by matching the best regions in the same country on length of stay
   and readmissions, converted to patients, cited costs and cited environmental factors (stated as ranges and as
   conditional where they depend on taking capacity out of use).
4. **A board app:** pick a region and in two minutes see its strain, recovery and efficiency, what it owns vs shares,
   what to do, and what closing its gaps would release.

### Key findings (in this scenario)
The numbers describe how this synthetic scenario was generated; the method is what transfers to real data.

| # | Finding | Number | How measured |
|---|---|---|---|
| 1 | ICU occupancy is back; ED timeliness is not | ED 4-hour below 2018–19 in **all 32 countries** at every tolerance (gaps 5.8–16.1 pts; mean −9.7, CI −10.5 to −8.9); ICU occupancy within ±2 pts in all 32 | 2024 vs each region's 2018–19 mean; bootstrap over countries |
| 2 | Most of a region's position is shared with its country; readmissions are the most its own | Own share of between-region differences: ED 13%, waits 14%, ICU 14%, stay 3%, **readmissions 91%** (78% → 42% raw when people, not regions, are counted) | Nested variance components; permutation placebo; stable 2022–24 |
| 3 | Owned gaps release capacity, mostly through length of stay | **90 of 212** regions own a gap; closing it to the national average releases a median **4.5%** of their bed-days (84% via length of stay) | Shrinkage-adjusted rates; beyond-noise rule; occupancy assumed 70–90% |
| 4 | No pre-pandemic, spending or workforce measure explains recovery or strain within a country | **0 of 32** confirmatory driver tests survive FDR; a gradient-boosted model is not reliably better than a linear one | Country-clustered, income-adjusted regressions; grouped CV |

**Headline recommendation:** read every gauge against national peers and act where the region owns the gap: set
length-of-stay and readmission targets where the region is above its national average beyond noise, and coordinate
nationally on ED and waits. For GBR-R07, a UK region with both gaps, that is about **210,000 bed-days a year (≈710
beds, ≈30,000 more admissions, ≈£72m of capacity at the NHS marginal excess-bed-day cost)**: an estimate, with ranges
and caveats in [`reports/impact_assessment.md`](reports/impact_assessment.md).

---|---|---|---|
| 1 | Demand has normalised; throughput has not | ED 4-hour back to 2018–19 in **0 of 32** countries (gaps 5.8–16.1 pts; mean −9.7, CI −10.5 to −8.9); ICU occupancy back near baseline | 2024 vs each region's 2018–19 mean; bootstrap over countries |
| 2 | Most of a region's position is national; readmissions are its own | Region's own share of between-region differences: ED 13%, waits 14%, ICU 14%, length of stay 3%, **readmissions 91%** (42% if regions are population-weighted) | Nested variance components, 2024 levels; stable 2022–24 |
| 3 | Matching the best regions in the same country releases capacity, mostly via length of stay | Typical region **~5% of occupied bed-days** (1.2% against the national average); 84% from length of stay | Shrinkage-adjusted benchmarks; occupancy assumed 70–90% |
| 4 | Nothing measured predicts recovery or explains strain within a country | **0 of 32** driver associations survive FDR; gradient boosting never beats a linear model | Country-clustered, income-adjusted regressions; grouped CV |

**Headline recommendation:** read every gauge against national peers and act where the region owns the gap: set
length-of-stay and readmission targets against the best regions in the same country, and coordinate nationally on ED
and waits. For the median UK region (GBR-R10) that is about **296,000 bed-days a year (≈1,010 beds, ≈44,000 more
admissions, ≈£102m of capacity at the NHS marginal excess-bed-day cost)**: an estimate, with ranges and caveats in
[`reports/impact_assessment.md`](reports/impact_assessment.md).

---

## Deliverables map
| Brief deliverable | Where |
|---|---|
| Analytical report (exec summary, analysis, method notes, recommendations) | [`reports/analytical_report.md`](reports/analytical_report.md) |
| The 14 required analyses | [`reports/required_analyses.md`](reports/required_analyses.md), app page *Required analyses* |
| Impact assessment (bed-days, readmissions, spend, environment) | [`reports/impact_assessment.md`](reports/impact_assessment.md) |
| Code: cleaning, EDA, analysis, models | [`src/healthtrack/`](src/healthtrack) (one command: `python -m healthtrack.pipeline`) |
| Trained models, saved with code to reproduce | [`artifacts/models/`](artifacts/models) (JSON parameters) + `src/healthtrack/models.py` |
| Interactive dashboard | [`app/`](app) (Streamlit) |
| Dataset, raw and processed | [`data/raw/`](data/raw) (read-only), [`data/processed/`](data/processed) |
| Pitch deck (PDF, ≤12 slides) | [`presentation/HealthTrack_Snickers_deck.pdf`](presentation/HealthTrack_Snickers_deck.pdf) |
| Demo video (< 10 MB) | `<add link or file once recorded>` (plan: [`presentation/demo_guide.md`](presentation/demo_guide.md)) |
| Method, robustness, responsible use | [`reports/robustness_responsible_ai.md`](reports/robustness_responsible_ai.md), [`reports/data_quality_report.md`](reports/data_quality_report.md) |
| Independent reviews and how they were resolved | [`review/`](review) |
| Decisions and assumptions | [`DECISIONS.md`](DECISIONS.md) |

Every chart carries the footer *"Synthetic data: simulated for the Health Track scenario. Not real health system
performance."* (enforced in code and tested).

---

## How to run
Requires Python 3.12 (3.11+ works).

```bash
python -m venv .venv
# Windows: .venv\Scripts\python.exe   macOS/Linux: .venv/bin/python
.venv/Scripts/python.exe -m pip install -r requirements.txt

# regenerate every artifact from data/raw (about 5-10 minutes; chart export needs Chrome for kaleido)
PYTHONPATH=src .venv/Scripts/python.exe -m healthtrack.pipeline      # PowerShell: $env:PYTHONPATH="src"

# tests (35): data integrity, models, impact arithmetic, advice wording, figure footers, app pages (AppTest)
.venv/Scripts/python.exe -m pytest

# app
.venv/Scripts/python.exe -m streamlit run app/Home.py
```
The processed data and model artifacts are committed, so the app runs without regenerating anything.

## Deploy on Streamlit Community Cloud
1. Push this repository to a **public** GitHub repository (brief rule: all deliverables public).
2. At [share.streamlit.io](https://share.streamlit.io) choose *Create app* → *Deploy a public app from GitHub*.
3. Repository: your repo; branch: `main`; **main file path: `app/Home.py`**; Python version: 3.12 (Advanced settings).
4. Deploy. Dependencies come from `requirements.txt`; theme from `.streamlit/config.toml`. No secrets are needed.
5. Paste the app URL at the top of this README and on the title slide.

## Repository layout
```
app/                Streamlit app (Home.py + app_pages/)
src/healthtrack/    pipeline modules (data, forensics, prep, required analyses, models, drivers, impact, charts, advice)
data/raw/           original data (read-only)      data/processed/  derived tables (parquet)
artifacts/          JSON results and saved models   configs/         cited environmental and cost factors
reports/            reports and figures             review/          independent reviews and resolution ledgers
presentation/       slides, script, judges' Q&A     tests/           pytest suite
```

## Data and limits (short)
Synthetic panel of 212 fictional regions in 32 real countries, quarterly 2018–2024 (5,936 region-quarters) plus an
annual staff survey (1,484 region-years). No supply, waste, procurement or emissions data exist, so SDG 12 themes are
**proxies**. Crude rates (mortality, cardiovascular, cancer, excess mortality) are not age-standardised and are never
ranked across countries. Spend is nominal USD. Full list: [`reports/robustness_responsible_ai.md`](reports/robustness_responsible_ai.md).
