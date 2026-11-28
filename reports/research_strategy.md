# Research strategy (Mission 3, revised after independent review)

Evidence: `artifacts/discovery_probes.json` (exploratory probes, `python -m healthtrack.discovery`) and
`artifacts/strategy_checks.json` (corrected checks, `python -m healthtrack.strategy_checks`). Review and resolutions:
`review/m03_review_resolution.md`. Baseline = 2018–19 mean; "2024 gap" = 2024 mean minus own baseline (D010).
CIs resample countries (32 clusters, D014). All figures: in this scenario. Everything here is exploratory and is
re-confirmed in Missions 5–12.

## 1. What an average, competent, top and winning submission looks like
| Tier | Likely output |
|---|---|
| Average | 14 required charts, a filter dashboard, "UK waits are high", a correlation heatmap |
| Competent | The above plus a strain index, a recovered/not-recovered table, a spend-per-outcome scatter |
| Top | Indices with sensitivity tests, honest proxies, bed-days released, a clean board dashboard |
| **Winning** | One decision-changing idea, proved with a number and its uncertainty, that tells this board where *its own* effort pays, with the top tier done cleanly |

Overused: one composite "health score", ranking countries on crude rates, ICU as *the* pandemic metric,
urban/rural splits (an artefact here), SHAP on an unneeded model.
Unchallenged assumptions: "recovered" is one thing; a region's gap is the region's fault; spending more improves
recovery; workforce deterioration explains the ED fall.

## 2. Candidate questions and evidence status
Ranked on evidence, not self-scores (critic #16). "Exploratory" = chosen after looking; BH-FDR over all 35 p-values from discovery and checks: 5 survive (critic #12, round 2).

| # | Question | Evidence (in this scenario) | Status |
|---|---|---|---|
| C1 | Does "recovered" depend on the gauge? | By 2024, ED 4-hr (throughput) is back within tolerance in **0/32 countries** at every threshold tested (±2, ±3, ±5 pts); gaps −5.8 to −16.1 pts. ICU occupancy (demand) is back in 24–32/32 depending on tolerance (±1 to ±3 pts); waits in 4–10/32 (within 5–20%). Mean ED gap −9.7 pts [CI −10.5, −8.9], population-weighted −12.0; waits ×1.30 [1.21, 1.41], pop-weighted ×1.27; ICU −0.2 [−0.4, 0.03] | Strong for ED; reframed as demand vs throughput (critic #3) |
| C2 | What part of a region's position does it own? | Nested variance components (country / region / quarter noise; unbiased in simulation), 2024 **levels**, regional share of between-region signal: ED 13% [8, 22], waits 14% [10, 21], ICU 14% [8, 26], LOS 3% [2, 8], **readmissions 91% [81, 100]**. **Gaps** since 2019: ED 2% [0, 12], waits 0%: the change is national *by scenario design* (shocks are applied per country) | **Flagship** (levels); gap result is design context |
| C3 | Is the gap a scripted common curve? | Direction is universal, size is not: ED between-country SD 2.48 vs 0.43 from noise (5.8×); waits 0.15 vs 0.019 log (7.9×) | Supports C2 |
| C4 | Do shorter-LOS regions pay in readmissions? | Within country, 2023–24: +0.13 readmission pts per 1 SD (0.46 days) longer LOS, 95% CI [−0.06, 0.31], p = 0.19. Shorter-stay regions do not show higher readmissions; an increase above ~0.06 pts per SD shorter is ruled out. Association only | Supports S1 |
| C5 | Did regions that ran hot before the pandemic fare worse? | Within country: base ICU r = 0.01 (p = 0.84), base vacancy r = 0.10 (p = 0.19), base waits r = −0.10 (p = 0.15); none survive FDR | Not supported |
| C6 | Does shock size carry into the 2024 gap? | Additive model, base waits as covariate (critic #11): 0.25 wk of 2024 gap per wk of acute shock, CI [0.10, 0.40]; small (≈0.2 wk per SD of shock) | Supported, small |
| C7 | Did workforce deterioration go with the ED fall? | Between countries (n = 32, wide CIs), adjusted for income group and baseline ED: a bigger burnout rise goes with a *smaller* ED fall (+2.0 pts per burnout pt, CI 0.6–3.4; survives FDR); vacancy null (CI −1.4, 1.1). Within-country test has no power (ED gap is national) and is not counted | Not supported; opposite-sign association reported as unexplained |
| C8 | Is higher spend associated with better recovery? | Between countries, adjusted for income group: ED gap coef 0.01 per log USD, CI [−2.5, 2.5]; wait ratio −0.06, CI [−0.26, 0.13]. Nominal USD (no PPP in data) | Not supported (wide CI) |
| C9 | Is vacancy linked to burnout? | r = 0.58 pooled; correlation 0.50 net of region and year effects (the D9 slope net of the same effects is +0.76 burnout pts per vacancy pt: a different statistic) | Required item D9 |
| C10 | Workforce (t) vs performance (t+1)? | 6 two-way FE tests; one at p = 0.018 does not survive FDR | Not supported |
| C11 | Was ED's worst moment the acute phase? | No: ED rose in 2020 Q2 (83.5% vs 81.2%) and bottomed in 2022 Q3 (64.6%); worst quarter in 2022 for 30/32 countries | Required item A2; context |
| C12 | Are strained regions identifiable now? | Region offsets within country are stable (split-half r 0.83–0.94), so targets are identifiable. This is how the generator is built, not a finding | Method enabler |

Blind spots (data cannot answer): actual supply, inventory, waste or emissions; admissions volumes (so bed-days need
an occupancy assumption); costs per bed-day by region; PPP spend; age-standardised rates; any cause.

## 3. Flagship thesis: "Separate what you share from what you own"
> In this scenario, demand has normalised (ICU occupancy back near baseline) but throughput has not: ED 4-hour
> performance is below its 2018–19 level in all 32 countries, by 5.8 to 16.1 points, and elective waits are about 30%
> longer. A board reading its own dashboard cannot tell which part of that is its region's doing. Splitting each
> gauge into what is shared with the country and what belongs to the region gives a clear answer: for ED, waits and
> ICU, about **86% of the difference between regions is national** and about **14% is the region's own** (ED: a
> regional SD of 2.8 points, real and stable year to year). For **readmissions it is the reverse: 91% is the
> region's own**. LOS is almost entirely national (3% regional).

**Revision after the Mission 12 review.** Weighting regions by population lowers the readmission regional share
(raw 78% → 42%) but it stays the most regional of the five metrics. In bed-day terms, length of stay against national peers
supplies 84% of releasable capacity (readmissions 16%), so the board's capacity lever is LOS first, readmissions second.

**Board decision this supports.** Read every gauge against national peers, not against the global league table, and
act where the region owns the difference: (1) on ED, waits and ICU, act only where the region sits outside its
national peers by more than noise, which the dashboard flags; (2) on readmissions, where regions differ most and
persistently, set a target against the national best quartile. Bed-days that would free are a **scenario**, sized
under a stated admissions assumption in Mission 10, because admission volumes are not in the data.

**Context, labelled as design:** the *recovery gap since 2019* is national (regional share 0–2%), because the scenario
applies pandemic shocks per country. That is shown as context, not presented as a discovery.

**Why defensible:** one estimator for every metric, unbiased in simulation (recovers known components 4.02 / 1.00 /
0.249 vs truth 4 / 1 / 0.25), with country-bootstrap CIs. **Why transferable (scalability):** the decomposition runs on
any authority's region-quarter panel; the outputs (what you own vs share) carry over even though these values are synthetic.

### Supporting investigations
- **S1. Where regions differ persistently, and SDG 12 (C2, C4):** readmissions above the national benchmark (persistent
  regional variation), sized as bed-days only under a stated admissions assumption, and (if cited factors are found)
  environmental ranges. Not a claim that any region has reduced readmissions: nothing in the data shows that.
- **S2. What does not explain recovery (C5, C7, C8, C10):** pre-pandemic load, workforce deterioration and spending
  are not associated with recovery in the expected direction (exploratory, CIs given). Board implication: there is
  no evidence in this scenario that buying spend or watching workforce surveys predicts throughput recovery.
- **S3. Throughput vs demand (C1, C3, C11):** the context chart. ED improved during the acute phase and fell
  afterwards; demand gauges recovered first.

## 4. Mapping to the brief's required outputs
| Brief item | Where it lives |
|---|---|
| A1–A3 (ICU, ED, respiratory) | Mission 5; A2 doubles as S3 context |
| B4–B6 (elective waits) | Mission 5; B4's "similar amount" count relates to C3's national variation |
| C7 (spend UK vs EU) | Mission 5 |
| D8–D11 (workforce) | Mission 5; D9 = C9 |
| E12–E14 (disease trends) | Mission 5, with crude-rate and "recorded" caveats |
| Q1 strain index | Mission 11: 2024 levels of ED shortfall, waits, ICU occupancy, bed supply, vacancy; weights shown; rank stability under weight perturbation; region rank both overall and within country |
| Q2 recovery | Mission 11: per gauge vs own 2018–19 baseline, thresholds tied to noise SD; combined label; each region's gap split into shared / national / regional |
| Q3 efficiency | Mission 11: outcomes per $ and per staff *between countries* (within-country spend CV 3.6% is noise), income-group caveat, nominal USD; readmissions and LOS *within country* vs national peers |
| Wastage, impact | Mission 10: bed-days per region and per 100k; occupancy range; national median and best-quartile benchmarks; readmissions above benchmark; no global totals |
| Environment | Mission 10: only with cited per-bed-day factors; otherwise bed-days only |

## 5. Competitive differentiation matrix
| Differentiator | Conventional | Ours | Defensibility | Board value |
|---|---|---|---|---|
| Own-vs-shared decomposition (levels and gaps, one estimator) | Rank regions on raw values | Show which part of each gauge a region owns, with CIs; flag only differences beyond noise | High (unbiased in simulation, bootstrap CIs) | High: changes which gauges a regional board acts on |
| Demand vs throughput recovery | One "recovered" flag | Per gauge, in countries, threshold-robust | High | Medium-high |
| Readmissions as the most regional metric | LOS as the waste metric | Readmissions 91% regional vs LOS 3%; bed-days as an assumption-labelled scenario | High | High (SDG 12 link) |
| Hypotheses tested and not supported | Positive findings only | Exploratory nulls with CIs and FDR | High | Medium |
| Noise-aware rankings | Rank to one decimal | Split-half reliability; flag ties within noise | High | Medium |
| Cited environmental ranges | Invented factors | Low/central/high with sources, or bed-days only | Conditional on sources | High |
Benchmark caveat (critic #7): an income-group LOS benchmark would locate most "waste" in Japan and Korea's structural
bed-heavy model of care; mentioned once, not used.

## 6. Remaining risks
- Synthetic data: the decomposition describes the generator. Stated as "in this scenario"; the method is the transferable product.
- 2024 is still moving (ED 70.8 → 72.2 across 2024): "not recovered by 2024".
- Bed-days need an occupancy and admissions assumption (not in data): stated as ranges.
- The opposite-sign burnout–ED association is unexplained; reported, not interpreted.
- Regional readmission gaps are relative to national peers; a board in a uniformly poor country sees a small regional gap.
