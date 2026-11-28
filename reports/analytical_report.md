# CapacityCompass analytical report: what your region owns

**Find the strain. Free the capacity.**

*For the board of a regional health authority (procurement, capacity and sustainability decisions).*
*Team Snickers · Victor Babaniyi · Health Track (SDG 12)*

> **Synthetic data:** simulated for the Health Track scenario, not real health system performance. Every result is
> *in this scenario*, and the numbers describe how this scenario was generated; **the method is what transfers** to a
> real authority's data. The dataset supports associations, not causes. Every number states how it was measured;
> method notes are at the end, and every figure regenerates with `python -m healthtrack.pipeline`.

## Executive summary

CapacityCompass separates each gauge into the part a region owns and the part it shares with its country, then
estimates what closing the owned gaps would release. Four findings follow.

**1. ICU occupancy is back; ED timeliness is not.** In 2024 ICU occupancy (a utilisation measure) is back near its
2018–19 level (mean gap −0.2 points, 95% CI −0.4 to 0.03; within ±2 points in all 32 countries). ED 4-hour performance
is below its 2018–19 level in **all 32 countries at every tolerance tested (±2, ±3, ±5 points)**, by 5.8 to 16.1 points
(mean −9.7, CI −10.5 to −8.9); only 4 of 212 regions are within ±5. Elective waits are still ×1.30 their 2018–19 level.
*Measured: 2024 mean vs each region's own 2018–19 mean; country = mean of its regions; CIs bootstrap over countries.*

**2. Most of a region's position is shared with its country; readmissions are the most its own.** Of the difference
between regions in 2024, the region's own share is 13% for ED, 14% for waits, 14% for ICU and 3% for length of stay,
and **91% for readmissions** when regions are counted equally. Counting people instead (raw shares, population-weighted),
readmissions fall from 78% to 42% and ED rises from 13% to 24%: readmissions stay the most regional gauge either way.
When regions are shuffled at random across countries the method finds about 98% "regional" for every gauge, so the
national structure it reports is real structure in the data, not an artefact of the method.
*Measured: nested variance components (country / region / quarterly noise), validated on simulated data; stable 2022–24.*

**3. Gaps a region owns release capacity, mostly through length of stay.** 90 of 212 regions are above their national
average beyond noise on length of stay (51) or readmissions (56). Closing only those gaps, to the national average,
releases a median **4.5% of occupied bed-days** in those regions. For GBR-R07, a UK region with both gaps, that is about
**210,000 bed-days a year: about 710 beds, or 30,000 more admissions if reused, worth about £72m** at the NHS marginal
excess-bed-day cost. An ambition case (every region to its country's best quartile) gives about 5% for a typical region.
*Estimate: occupancy assumed 80% (70–90%); shrinkage-adjusted rates; no case-mix data. Length of stay supplies 84% of the bed-days.*

**4. No pre-pandemic, spending or workforce measure explains recovery or strain within a country.** In the
confirmatory driver analysis, **0 of 32** associations survive correction for multiple testing (income-adjusted between
countries). Of 35 earlier exploratory tests, 5 survived: regions hit harder by the shock still carry a small part of it
(0.25 weeks of 2024 gap per week of shock; same gauge, partly mechanical), and countries whose burnout rose more saw
*smaller* ED falls (opposite to the expected direction; unexplained). A gradient-boosted model was not reliably better
than a linear one, and neither predicted recovery (out-of-fold R² below 0).

> **Headline recommendation: read every gauge against your national peers, and act where your region owns the gap.**
> Set length-of-stay and readmission targets where your region is above its national average beyond noise (51 and 56
> regions here); coordinate nationally on ED and elective waits, where 86–87% of the difference between regions is
> national and a regional catch-up programme is unlikely to outpace the country.

![The flagship: what a region owns](figures/S1_signature_ownership.png)

---

## 1. Capacity: strain and the pandemic shock

**The shock (required analyses A1–A3, B4).** ICU occupancy rose from 72.3% to 81.8% between the Pre-Pandemic and Acute
phases (+9.5 points, CI 8.1–11.1). ED 4-hour performance *rose* in 2020 Q2 (83.5%) and was lowest in **2022 Q3
(64.6%)**, in the Recovery phase. Elective waits (mean of regions' median waits) rose from 9.0 to 17.0 weeks between
2019 and 2021. Recorded respiratory illness peaked in 2021 Q1 (11.2%) and was back to its 2018–19 level from 2023 Q1.
Several timing patterns are uniform across countries (burnout peaks in 2022 everywhere; ED's worst quarter is in 2022 in
30 of 32 countries), which most likely reflects how the scenario was built. All 14 items: `reports/required_analyses.md`.

![ED 4-hour performance](figures/A2_ed_quarterly.png)

**Q1, capacity strain index.** An equal-weighted index of the five standardised 2024 components the brief specifies:
ICU occupancy, ED 4-hour shortfall (100 minus the 4-hour %), elective waits, bed supply (fewer beds = more strain) and
vacancy rate. **86% of the differences in strain are between countries** (nested estimate). Most strained countries:
Uganda and Ethiopia (effectively tied), then the United Kingdom, Brazil and Malawi; least: Japan, Norway, United States,
New Zealand, Germany. Exact region ranks depend on the weights: across 2,000 random weightings the median region's rank
moves within a 93-place band (18 places from measurement noise alone). **Five regions stay in the most-strained quarter in
at least 95% of weightings: GBR-R05, BRA-R01, BRA-R04, ETH-R01, UGA-R03** (3 to 7 regions as that cut-off moves by ±5
ranks). ICU occupancy runs opposite to ED shortfall and bed shortage, so the index is a ranking summary, not a single
quantity. The full ranking with components for all 212 regions is in the app (*Compare regions*) and in
`data/processed/region_scores.parquet`.

**Q2, recovery.** Per gauge against each region's own 2018–19 baseline, as the share of its pandemic deterioration
undone by 2024. **ED: a median of 40% of lost ground recovered (5th–95th percentile 24–54%); 0 of 32 countries back.**
Elective waits differ between *countries*, not between regions within a country (the regional share of the waits gap is
0%): **9 countries recovered, 7 partly, 16 not**. ICU occupancy is back in almost every region. Region-level labels
repeat country membership and are sensitive to the "partial" threshold (117 of 212 throughput labels are stable across
the threshold grid), so the app shows the continuous share. The UK's 2024 waits are **×1.99 its own 2019 level, against
×1.29 for EU members**; the brief asks for this comparison, and the UK is the furthest of 32 countries (a selected extreme).
Sweden, Norway, Denmark, Finland and Germany were all back within 5% of 2019 by 2024 Q4.

![Recovery distribution](figures/Q2_recovery_distribution.png)

## 2. Supply availability: beds and staff
- **Beds** fell from 3.86 to 3.64 per 1,000 between 2018 and 2024 (mean of regions, −6%); 4.36 in high-income regions
  vs 0.63 in low-income regions in 2024.
- **ICU headroom:** at the 2021 Q1 peak, **114 regions** ran ICU occupancy above 85% (43 above 90%; 92 of the 114 in
  high-income countries). In 2024 one region does; mean headroom is 28.2 points.
- **Staff:** doctors plus nurses per 1,000 in 2024: 15.5 (high income) vs 1.2 (low income). Vacancy rates rose from
  6.8% (2018) to 11.1% (2022) and fell to 8.0% (2024). In 2022, **31 regions had more than 15% of funded posts vacant,
  9 of them in the UK**; in 2024, 4 did. UK vacancy rates were above EU members' in all 7 years (12.9% vs 7.8%).
- **Vacancies and burnout move together:** correlation 0.58 across 1,484 region-years; within regions over time the
  correlation is 0.76, and net of region and year effects the slope is +0.76 burnout points per vacancy point (CI
  0.62–0.90; the two 0.76 values are different statistics). Association only; neither predicted ED recovery.

![Vacancy and burnout](figures/D9_vacancy_vs_burnout.png)

## 3. Wastage and procurement

**Wastage proxy: bed-days above national peers** (no waste or supply data exist). Two cases (details and formulas in
`reports/impact_assessment.md`):
- **Owned:** 90 regions are above their national average beyond noise; closing to the average releases a median 4.5%
  of their occupied bed-days.
- **Ambition:** every region to its country's best quartile; a typical region releases 5.0% (1.2% if the benchmark is
  the national average instead: the benchmark choice changes the answer about 4×).

84% of releasable bed-days come from length of stay. Only 3% of between-region differences in length of stay are
regional, but that is a share of a very large between-country spread; within a country the absolute spread is about
0.46 days (≈6%), stable year to year, and it applies to every admission. Shorter-stay regions do not show higher
readmissions than their national peers (+0.13 points per standard deviation of stay, CI −0.06 to +0.31): an
association, not a tested trade-off. No case-mix data exist, so part of any gap may be sicker patients.

**Procurement proxy: Q3, outcomes for spend and staff.** Within a country regional spend barely differs (median
coefficient of variation 3.6%), so efficiency is judged between the 32 countries, within income group, excluding length
of stay (structural). More resources go with somewhat better waits and readmissions, but the estimates are imprecise:
**spend +0.58 SD per log-USD (CI −0.04 to 1.20); staff +0.68 SD per log staff-per-1,000 (CI −0.10 to 1.46)**. With
bootstrap rank intervals, only **Finland and New Zealand** are clearly among the best for their spend, and **Brazil,
France and South Korea** clearly among the worst. South Korea also sits on its income group's spend frontier, but only
because it is the lowest high-income spender. No association between spend and ED recovery was detectable (+0.01 points
per log-USD, CI −2.5 to +2.5, 32 countries): the interval cannot rule out effects of a quarter of the mean gap. Spend is
nominal USD, not PPP.

![Efficiency for spend](figures/Q3_efficiency_frontier.png)

## 4. Environmental impact and the value of released capacity
Released bed-days are capacity. In a strained system they will most likely be **reused**, so the benefit is patients
served; emissions and cash fall only if capacity is taken out of use. For GBR-R07 (owned gaps on both levers), per year:

| Measure (estimate) | Owned case (to UK average) | Basis |
|---|---|---|
| Bed-days released | about 210,000 (5.9% of occupied) | 80% occupancy; ambition case about 370,000 |
| Beds' worth of capacity | about 710 | Bed-days ÷ (365 × 80%) |
| More admissions if reused | about 30,000 | At the benchmark length of stay |
| Value of capacity | about £72m | £346 per excess bed day, NHS reference costs 2017/18 (marginal, not inflated) |
| CO2e, only if that capacity were taken out of use | 7,900–26,000 t | 37.9 / 125 kg per bed-day: two of three published settings (secondary sources) |

Cost is estimated only where a cited per-bed-day cost exists (UK, US); water and energy are not estimated because no
source could be verified. Sources and verification status: `reports/impact_assessment.md`.

![Releasable bed-days by country](figures/M10_impact_bed_days_by_country.png)

## 5. Recommendations for the board
Each recommendation has a trigger (the rule the app applies) and the number of regions it applies to in this scenario
(`artifacts/advice_counts.json`).

| # | Action | Trigger · regions | Evidence | Type | Monitor | Caveat |
|---|---|---|---|---|---|---|
| 1 | **Benchmark every gauge against national peers** before funding any programme; ask the national body for quarterly peer data | All 212 | Own share: ED 13%, waits 14%, ICU 14%, readmissions 91% (42% per person) | Immediate | Own part beyond noise, per gauge | Shares describe this scenario |
| 2 | **Length-of-stay target to the national average**, after a case-mix review with clinical leads; best quartile as an optional ambition | Stay above national average beyond noise · 51 (ambition only: 67) | 84% of releasable bed-days | Reversible | Length of stay; readmissions as guardrail | No case-mix data |
| 3 | **Readmission target** | Readmissions above national average beyond noise and ≥0.5 pts from the best quartile · 56 | Readmissions are the most regional gauge | Reversible | 30-day readmission vs peers | Not all readmissions avoidable |
| 4 | **Coordinate nationally on ED and waits**: propose a joint national recovery programme and shared peer reporting; fund regional action only where the region is worse than peers beyond noise | National gap large · 103; region worse beyond noise: ED 40, waits 47 | ED below baseline in all 32 countries; 86–87% of differences national | Medium term | ED 4-hour, waits vs 2019, national trend | Recovery gaps national by scenario design |
| 5 | **Treat spending increases as unproven for recovery**: ask for outcome evidence before buying capacity, and release owned capacity first | Spend proposals | Spend and staff associations with outcomes positive but inconclusive; spend–recovery undetectable | Procurement policy | Outcomes per USD and per staff | 32 countries; nominal USD |
| 6 | **Collect and monitor what would change these answers**: admissions, case mix, bed occupancy, cost per bed-day, waste and energy metering; vacancies and burnout together | All | Each replaces an assumption above; vacancy–burnout move together | Long term | Data completeness; annual survey | |

## Method notes
- **Data:** 5,936 region-quarters (212 regions, 32 countries, 2018 Q1–2024 Q4) and 1,484 region-year staff surveys.
  No nulls, duplicates, orphan keys or impossible values; 2 borderline outliers in ~77,000 cells, none removed.
- **Conventions:** "overall" = unweighted mean of regions, population-weighted shown as sensitivity; country = mean of
  its regions; baseline = 2018–19 (2020 Q1 already shows onset); "2024" = mean of its four quarters; CIs bootstrap over countries.
- **Own vs shared:** nested random-effects variance components by ANOVA moments, noise removed; unbiased on simulated
  panels; permutation placebo (regions shuffled across countries) gives about 98% regional for every gauge.
- **Strain:** z-scores of the five 2024 components (signed so + = more strain), equal weights; robustness by Dirichlet
  weight draws, leave-one-out, quarter bootstrap, PCA.
- **Recovery:** gap vs own baseline per gauge; "recovered" = within 2 noise standard errors; "partial" = at least half
  of the worst-phase deterioration undone; primary number = share of lost ground recovered.
- **Efficiency:** country means; outcome = mean of z(−log waits) and z(−readmission); regressed on log spend (and,
  separately, log staff) with income group; frontier within income group; frontier membership and rank intervals bootstrapped.
- **Owned gap:** above the national average by more than 2 standard errors of an 8-quarter mean; at 2 SE about 1 region
  in 40 is flagged by chance, so confirm over two years.
- **Tests:** confirmatory drivers family 32 tests, Benjamini–Hochberg FDR, 0 survive; exploratory family 35 tests, 5 survive.
- **Measurement traps respected:** crude rates never ranked across countries; recorded cancer incidence explained as
  detection (high-income ×10.1 low-income in 2024); excess mortality is not analysed beyond the required items; urban/rural
  and seasonal patterns are absent by design and not reported.
- **Reviews:** independent methodological reviews at Missions 3 (two rounds), 12 and 16 (two reviewers, one on a
  different model); every finding is resolved or answered in `review/`.
- **Fragility of every headline:** `reports/robustness_responsible_ai.md`.
