# Mission 16: final adversarial review and resolution ledger

Two independent reviewers read the same packet (`review/evidence_packet/m16/`: deliverables as judges see them plus
evidence artifacts) without seeing each other's conclusions:
- **A:** fresh `scientific-critic` instance (Claude, same model family as the author).
- **B:** `scientific-critic` run on a **different model** (Sonnet), per Master Mission §23.

Both reviewed the pre-fix submission (commit `e613e32`). Findings that both raised independently are marked **A+B**.

## Resolutions
| # | Raised by | Finding (condensed) | Resolution |
|---|---|---|---|
| 1 | A+B | "0 of 32 / nothing predicts recovery" contradicted by 5 of 35 exploratory FDR survivors; test count 32/33/35 inconsistent; slide 10 uses a survivor | **Fixed.** Two named families everywhere: confirmatory drivers 32 tests, 0 survive (code now counts 32, excluding the circularity demonstration row); exploratory 35, 5 survive (shock size → waits gap, same gauge, partly mechanical; burnout opposite-sign, unexplained). Claim narrowed to "no pre-pandemic, spending or workforce measure". "Calendar coincidence" removed |
| 2 | A+B | "GBM never beats linear" false (OOF R² higher on 2 of 3 targets) | **Fixed.** "Not reliably better: gains smaller than fold-to-fold SD (0.55–0.75); neither predicts recovery" |
| 3 | A+B | "Under every weighting" false (rule is rank_p95); hard-coded in advice.py | **Fixed** in report, deck, script, Q&A, robustness and `advice.py`: "top quarter in ≥95% of 2,000 weightings (3–7 by cut-off)"; test asserts the phrase is gone |
| 4 | A+B | Featured GBR-R10 below the app's readmission threshold; app said "no owned gap" while the deck credited 296k bed-days | **Fixed, and a deeper inconsistency found:** the impact estimate moved *every* region to the best quartile, while the app's "own" flags compare with the national *average*. Impact now reports an **owned case** (only gaps above the national average beyond 2 SE, closed to the average: 90 regions, median 4.5%) and an **ambition case** (best quartile: typical 5.0%). App advice uses the impact module's owned flags (same window and noise rule). Example changed to GBR-R07 (owns both gaps). New test: app and impact must agree on owned gaps |
| 5 | A+B | 91% vs 42% not like-for-like; shares are generator structure, not labelled for the board | **Fixed.** Like-for-like raw shares quoted (readmissions 78% → 42%, ED 13% → 24%). "Numbers describe this scenario; the method transfers" added to README, report, slide 4 and app caption. **Permutation placebo added:** shuffling regions across countries gives ~98% regional for every gauge, so the national structure is real structure, not a method artefact |
| 6 | A+B | LOS is the main lever but only 3% regional | **Answered** in report §3, impact assessment and Q&A: 3% is a share of a very large between-country spread; within-country absolute spread is about 0.46 days (≈6%), stable, and applies to every admission. "Owned" defined as an absolute gap beyond noise |
| 7 | A+B | "Demand / throughput" are proxies stated as measurements | **Fixed:** "ICU occupancy (a utilisation measure) is back; ED timeliness is not" |
| 8 | A+B | Q3 per-staff efficiency missing; best/worst names without uncertainty; South Korea contradiction | **Fixed:** staff +0.68 SD (CI −0.10 to 1.46) added; bootstrap rank intervals; only "clearly" best (Finland, New Zealand) and worst (Brazil, France, South Korea) named; South Korea frontier membership explained (lowest high-income spender, by construction) |
| 9 | B | Waits recovery counts by region are pseudo-replication (waits gap 0% regional) | **Fixed:** reported by country (9 / 7 / 16) with within- vs between-country spread |
| 10 | A | Impact headline over-precise and at the ambitious end | **Fixed:** owned case leads; figures rounded to 2 significant figures; ambition case labelled as such |
| 11 | A+B | Spend: "weakly associated" and "not associated with recovery" overstate; rec 5 a non-sequitur | **Fixed:** "positive but inconclusive"; spend–recovery "not detectable; CI cannot rule out ±2.5 pts"; rec 5 reworded to "treat spending increases as unproven for recovery" |
| 12 | A+B | "Townsend et al." unverified; two carbon factors secondary | **Fixed:** author removed (title + DOI only); verification level (primary/secondary) shown in report, app and Q&A |
| 13 | A+B | Recommendations lack triggers, counts; "coordinate nationally" has no ask | **Fixed:** each recommendation lists its trigger and the number of regions it fires for (`artifacts/advice_counts.json`, generated in the pipeline); rec 4 now proposes a joint national programme and shared peer reporting |
| 14 | A+B | Rounding and count mismatches (beds 1,010 vs 1,012; 7 vs 6 recommendations; review counts) | **Fixed:** 2-significant-figure headline rounding; 6 recommendations in report and deck; review history stated identically |
| 15 | A | Q&A CI wording ambiguous (81–91%) | **Fixed:** "point estimates 89%, 81%, 91% for 2022–24; 2024 CI 81–100%" |
| 16 | A+B | D9 0.50 vs 0.76 | **Clarified:** 0.50 = correlation net of region and year effects; 0.76 = slope net of the same effects (and, separately, the within-region correlation) |
| 17 | B | "No region recovered ED" is tolerance-dependent at region level | **Fixed:** "0 of 32 countries at every tolerance; 4 of 212 regions within ±5 points" |
| 18 | A | A1 "rose in all 32" (Australia within noise); B4 "median" vs mean convention; E12 "similar amount" | **Fixed** in the report generator |
| 19 | A | Label stability of Q2 not disclosed (117/212) | **Fixed:** stated in report §1 |
| 20 | B | Advice "beyond noise" flags not corrected for multiplicity | **Disclosed:** about 1 in 40 regions flagged by chance at 2 SE; advice caveat says confirm over two years |
| 21 | B | UK extremes are selected; uniform timing patterns are generator signatures | **Disclosed** in report §1 |
| 22 | A+B | App URL, repo URL, demo video missing | **User action** (needs the user's GitHub and Streamlit accounts): `SUBMISSION_CHECKLIST.md`; README deliverables map has a video row |
| 23 | B | Script word count (~1,200 estimated) | **Not accepted:** measured 1,016 words before revision; 917 after (≈8 min with pauses) |
| 24 | B | Split-half r 0.93 misattributed | **Not accepted:** it is correct for both ED (0.929) and readmissions (0.931); source now cited (`reports/dataset_intelligence.md`) |
| 25 | B | Spend–recovery null rests on n = 19 | **Not accepted:** the model uses all 32 countries with income-group terms; n now stated |

## Found while fixing (not raised by either reviewer)
- **Stale cache in a long-running server:** after artifacts were regenerated, the running app served old cached data and
  crashed (`KeyError`). AppTest passed because it starts fresh. All loaders are now keyed on file modification time.

## Scores (as given by the reviewers on the pre-fix submission, out of 10)
| Criterion | A | B |
|---|---|---|
| Problem relevance & understanding | 8 | 8 |
| Innovation & creativity | 6 | 7 |
| Technical implementation | 6 | 7 |
| Impact & scalability | 6 | 6 |
| UX & product design (app not deployed at review time) | 5 | 5 |
| Presentation & pitch | 7 | 7 |
| Day 2: quality of insights & recommendations | 6 | 6.5 |

These are the reviewers' scores before the fixes above; they are not re-scored by the author.
