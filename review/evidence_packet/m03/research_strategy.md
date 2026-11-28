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
Ranked on evidence, not self-scores (critic #16). "Exploratory" = chosen after looking; BH-FDR over 26 exploratory tests (critic #12).

| # | Question | Evidence (in this scenario) | Status |
|---|---|---|---|
| C1 | Does "recovered" depend on the gauge? | By 2024, ICU occupancy (demand) is back within ±2 pts of baseline in **32/32 countries**; ED 4-hr (throughput) is back in **0/32** (gaps −5.8 to −16.1 pts); waits within 10% in 7/32. Invariant across a 27-cell threshold grid. Mean ED gap −9.7 pts [CI −10.5, −8.9]; waits ×1.30 [1.21, 1.41]; ICU −0.2 [−0.4, 0.03] | Strong; reframed as demand vs throughput (critic #3) |
| C2 | How much of a region's gap is its own? | Beyond the shared scenario-wide gap, **national** differences carry 90% of the ED gap signal and ~100% of the waits signal; the **regional** part is at noise level (ED regional SD 1.31 vs 1.03 noise; waits 0.042 vs 0.046). By contrast, **78% of region-level readmission variation in 2024 is within country**; LOS only 2% | **Flagship** |
| C3 | Is the gap a scripted common curve? | Direction is universal, size is not: ED between-country SD 2.48 vs 0.43 from noise (5.8×); waits 0.15 vs 0.019 log (7.9×) | Supports C2 |
| C4 | Do shorter-LOS regions pay in readmissions? | Within country, 2023–24: +0.27 readmission pts per LOS day, 95% CI [−0.14, 0.68], p = 0.19. Rules out an increase larger than ~0.14 pts per day shorter. Association only | Supports S1 |
| C5 | Did regions that ran hot before the pandemic fare worse? | Within country: base ICU r = 0.01 (p = 0.84), base vacancy r = 0.10 (p = 0.19), base waits r = −0.10 (p = 0.15); none survive FDR | Not supported |
| C6 | Does shock size carry into the 2024 gap? | Additive model, base waits as covariate (critic #11): 0.25 wk of 2024 gap per wk of acute shock, CI [0.10, 0.40]; small (≈0.2 wk per SD of shock) | Supported, small |
| C7 | Did workforce deterioration go with the ED fall? | Between countries, adjusted for income group and baseline ED: a bigger burnout rise goes with a *smaller* ED fall (+2.0 pts per burnout pt, CI 0.6–3.4; survives FDR); vacancy null (CI −1.4, 1.1). Within country null (no power: ED gap is national) | Not supported; opposite-sign association reported as unexplained |
| C8 | Is higher spend associated with better recovery? | Between countries, adjusted for income group: ED gap coef 0.01 per log USD, CI [−2.5, 2.5]; wait ratio −0.06, CI [−0.26, 0.13]. Nominal USD (no PPP in data) | Not supported (wide CI) |
| C9 | Is vacancy linked to burnout? | r = 0.58 pooled; 0.50 net of region and year effects | Required item D9 |
| C10 | Workforce (t) vs performance (t+1)? | 6 two-way FE tests; one at p = 0.018 does not survive FDR | Not supported |
| C11 | Was ED's worst moment the acute phase? | No: ED rose in 2020 Q2 (83.5% vs 81.2%) and bottomed in 2022 Q3 (64.6%); worst quarter in 2022 for 30/32 countries | Required item A2; context |
| C12 | Are strained regions identifiable now? | Region offsets within country are stable (split-half r 0.83–0.94), so targets are identifiable. This is how the generator is built, not a finding | Method enabler |

Blind spots (data cannot answer): actual supply, inventory, waste or emissions; admissions volumes (so bed-days need
an occupancy assumption); costs per bed-day by region; PPP spend; age-standardised rates; any cause.

## 3. Flagship thesis: "Know which part of the gap is yours"
> In this scenario, demand has normalised everywhere: ICU occupancy is back to baseline in all 32 countries. Throughput
> has recovered nowhere: ED 4-hour performance is below baseline in all 32 countries (by 5.8 to 16.1 points) and
> elective waits are still about 30% longer. **But almost none of that remaining gap is regional.** Once the shared
> gap is removed, about 90% of what separates one region's ED gap from another's, and essentially all of the waits
> gap, comes from which country it is in. The part a regional board actually owns is different: **readmissions**,
> where 78% of region-to-region variation is within country, and stable from year to year.

**Board decision this supports:** split the plan in two. (1) Recovery of ED and waits is a national-programme problem:
the board's job is to benchmark against national peers and lobby/coordinate, not to fund a regional catch-up
expecting to outpace its country. (2) The regional budget for "waste" goes to closing the readmission gap to the
national best quartile. That frees bed-days (sized in Mission 10, with stated assumptions) with no detectable LOS
trade-off.

**Why this is defensible:** each claim is a country-level count or a variance share with a noise benchmark, robust
across thresholds and with CIs. **Why it is transferable (scalability criterion):** the shared/national/regional
decomposition runs on any health authority's panel, with no domain-specific model.

### Supporting investigations
- **S1. The regional lever and SDG 12 (C2, C4):** readmissions above the national benchmark, and the small within-country
  LOS excess, converted to bed-days and (if cited factors are found) environmental ranges.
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
| Shared / national / regional gap decomposition | Rank regions on raw gaps | Show which part each region owns, with noise benchmarks | High (variance shares vs noise) | High: changes where the regional budget goes |
| Demand vs throughput recovery | One "recovered" flag | Per gauge, in countries, threshold-robust | High | Medium-high |
| Readmissions as the regional lever | LOS as the waste metric | Readmissions (78% regional) sized in bed-days; LOS mostly national (2%) | High | High (SDG 12 link) |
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
