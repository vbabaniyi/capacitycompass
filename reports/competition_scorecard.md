# Rubric-to-evidence traceability and scorecard (Missions 17–18)

Criteria are the brief's (Day 1 submission, Day 2 live). No official weights were given, so weights are equal (D003).
Scores come from the two independent final reviewers (Mission 16), not from the author; see `review/m16_review_resolution.md`.

## Day 1: submission
| Criterion | What the brief says wins it | Evidence in this submission |
|---|---|---|
| Problem relevance & understanding | Section 1 framing; SDG 12 made concrete through section 6 | README proposal; `reports/analytical_report.md` §§1–4 map to capacity, supply, wastage/procurement, environment; all 14 required analyses (`reports/required_analyses.md`); measurement traps respected (crude rates, "recorded", negative excess mortality) |
| Innovation & creativity | Strain, recovery and efficiency in one board view; honest proxies for waste | Own-vs-shared decomposition (`S1_signature_ownership`); per-region board view (`app/app_pages/region.py`); benchmarks against national peers; tested-and-rejected hypotheses reported |
| Technical implementation | Deployed app that works first time; reproducible code | One-command pipeline; fresh-clone regeneration; 33 tests incl. AppTest; estimator validated on simulated data; two independent reviews resolved (`review/`) |
| Impact & scalability | Released bed-days, readmissions, environmental ranges; a method any authority could rerun | `reports/impact_assessment.md` (bed-days, patients, cited UK/US costs, conditional carbon/waste); method needs only a region-by-quarter panel |
| User experience & product design | A board member can pick a region and see strain, recovery, efficiency and what to do in 2 minutes | Region page: three dials, own-vs-shared cards with noise flags, rule-based advice citing numbers, live impact scenario; `presentation/demo_guide.md` |
| Presentation & pitch | 12 slides, one story, each claim backed by a number | `presentation/HealthTrack_Snickers_deck.pdf` (12 slides, numbers read from artifacts) |

## Day 2: live presentation
| Criterion | Preparation |
|---|---|
| Understanding of the case study | Role, audience, dataset limits and traps rehearsed in `presentation/judges_questions.md` |
| Eloquence | Word-for-word script (`presentation/presentation_script.md`) |
| Time management | ~920 words ≈ 8 min with pauses (brief target 8–9 min); cut points marked |
| Answering questions with conviction | Q&A sheet: proxies, crude rates, causation, noise, weights, ML, impact size |
| Quality of insights and recommendations | 4 findings each with a number; 6 prioritised recommendations with evidence, type, monitoring and caveat |

## Scores (independent reviewers, pre-fix submission; out of 10)
| Criterion | Reviewer A (Claude) | Reviewer B (second model) | Main improvement asked | Done since |
|---|---|---|---|---|
| Problem relevance & understanding | 8 | 8 | Resolve the LOS paradox; say who decides what | Yes (report §3, rec 4 ask) |
| Innovation & creativity | 6 | 7 | Show the method is not restating labels; show decisions it changes | Placebo added; rule counts per recommendation |
| Technical implementation | 6 | 7 | One source of truth for test counts; rank CIs | Yes |
| Impact & scalability | 6 | 6 | Authority-level table; rounded, non-aggressive headline | Owned vs ambition cases; rule counts; rounding |
| UX & product design | 5 | 5 | Deploy; featured region must match the app | App/impact agreement fixed and tested; **deployment needs the user's account** |
| Presentation & pitch | 7 | 7 | Fix slides 5 and 10 | Yes |
| Day 2: insights & recommendations | 6 | 6.5 | Triggers, counts, ranges per recommendation | Yes |

Scores are the reviewers', given before the fixes; they are not re-scored by the author. Details: `review/m16_review_resolution.md`.
