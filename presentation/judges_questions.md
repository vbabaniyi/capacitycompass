# Likely judges' questions, with evidence-backed answers

All numbers *in this scenario*. File references point to the evidence.

## On the data and the brief's measurement traps
**Q: The data is synthetic. Isn't your "national vs regional" finding just how the generator was built?**
Yes: the numbers describe how this scenario was built, and I say so on the slide. The *recovery gap since 2019* being
national is true by design. The 2024 *levels* do carry stable regional offsets (ED regional SD 2.8 points; split-half
r 0.93 for ED and for readmissions, `reports/dataset_intelligence.md`). Two checks that the method is not just restating
labels: it recovers known values on simulated data, and when regions are shuffled across countries it finds ~98%
"regional" for every gauge. The transferable product is the method: any authority can run it on its own panel. (`reports/research_strategy.md`, `review/m03_review_resolution.md`)

**Q: You have no waste, supply or emissions data. How can you talk about SDG 12?**
Through labelled proxies, as the brief allows: avoidable bed use measured as length of stay and readmissions above the
best regions in the same country. Every output says "estimate". Carbon and cash are shown only as conditional on
capacity actually being taken out of use. Water and energy are not estimated, because I couldn't verify a source.
(`reports/impact_assessment.md`)

**Q: Did you rank countries on mortality or cancer?**
No. Those are crude, not age-standardised, so I never rank countries on them. Diabetes is the only age-adjusted measure.
For cancer, high-income regions *record* about 10 times more incidence than low-income ones; that mostly reflects
diagnosis, registries and age structure, not less cancer. (`reports/required_analyses.md` E12–E14)

**Q: Where do your carbon and cost factors come from?**
Cited, never invented, with the verification level stated: 45 kg CO2e per acute bed-day (Prasad et al., Int J Life
Cycle Assess 2022: paper read, primary); 37.9 kg ("Exploring the carbon impact of virtual wards in a large acute hospital",
BMJ Innovations 2025: from the publisher's press release, paper not read); 125 kg as an upper bound (whole-NHS footprint,
Tennison 2021, as cited by Desmond et al. 2023: secondary); WHO hazardous waste 0.2–0.5 kg per bed per day; NHS excess
bed day £346 (2017/18) and US hospital expense USD 3,297 per adjusted inpatient day (2024). (`configs/environmental_factors.yaml`)

## On causation and statistics
**Q: Are you claiming that shorter stays don't cause more readmissions?**
No. I report an association: regions with shorter stays than their national peers do not have higher readmissions
(+0.13 points per standard deviation of stay, CI −0.06 to +0.31). That bounds the trade-off in this data; it isn't a
trial. Hence the recommendation to keep readmissions as a guardrail metric.

**Q: How do you know the 91% isn't noise?**
It is noise-corrected. I estimate country, region and quarterly noise variance separately; the estimator recovers known
values on simulated panels (`tests/test_variance.py`). The 2024 95% CI is 81–100%; the point estimates for 2022, 2023
and 2024 are 89%, 81% and 91%. The caveat is weighting: on raw shares, counting people instead of regions moves it from
78% to 42%, still the highest of the five gauges.

**Q: Regions within a country aren't independent. Did you account for that?**
Yes. Every CI bootstraps over the 32 countries, and every regression clusters by country. Headline counts are in
countries (0 of 32), not regions.

**Q: You ran a lot of tests. How many false positives?**
Benjamini–Hochberg throughout. Confirmatory drivers family: 0 of 32 survive. Exploratory family: 5 of 35 survived. The
main ones: regions hit harder by the shock still carry a small part of it (0.25 weeks per week; the same gauge, so partly
mechanical), and countries whose burnout rose more saw *smaller* ED falls (opposite to the hypothesis, unexplained).
I use the second only to reject the burnout story, not as a finding.

**Q: Your strain index: how sensitive is it to the weights?**
Very, for exact ranks: across 2,000 random weightings the median region moves within a 93-place band. So I show tiers
and only name the 5 regions that stay in the top quarter in at least 95% of weightings (3 to 7 depending on that
cut-off). Measurement noise alone moves ranks far less (18 places). Strain is 86% national.

**Q: Why didn't you use machine learning?**
I tested it under country-grouped cross-validation. Gradient boosting was not reliably better: on two targets its
out-of-fold R² was slightly higher, but by less than the fold-to-fold variation (fold-to-fold SD 0.55–0.75), and on strain it was
worse. Recovery was unpredictable for both (out-of-fold R² below zero). So it adds complexity without reliable value. (`artifacts/drivers_summary.json`)

## On the recommendations
**Q: 210,000 bed-days for one region sounds large. How sure are you?**
It is an estimate with stated assumptions. It closes only GBR-R07's owned gaps, and only to the UK average (the
conservative case); the ambitious case, matching the UK's best regions, is about 370,000. Occupancy is not in the data
(70–90% assumed; 80% central), and there is no case-mix data, so part of a length-of-stay gap may be sicker patients.

**Q: Length of stay is only 3% regional. Why is it your main capacity lever?**
The 3% is a share of a very large spread *between countries* (Korea and Japan 16–18 days, Egypt 4). Inside a country
the spread is small in relative terms but real in absolute terms: about 0.46 days, stable year to year, and it applies
to every admission. "Owned" in my impact estimate means an absolute gap above national peers beyond noise; 51 regions
have one. Readmissions are where regions differ most relative to their country; length of stay is where the bed-days are.

**Q: Why the UK?**
The brief requires several UK comparisons, and the UK stands out: waits ×1.99 its 2019 level against ×1.29 for EU
members, vacancies above EU members' in all seven years (12.9% vs 7.8%), and the slowest fall in burnout after 2022 of
19 high-income countries. All of these are associations.

**Q: Would this work for a real authority?**
The method needs only a region-by-quarter panel of the same gauges. The app's region page, the decomposition and the
impact estimate rerun on any such panel. The pipeline regenerates every number with one command.

## Practical
**Q: What if the live app fails?** Use the deck plus the PNG figures in `reports/figures/`, or run it locally (`streamlit run app/Home.py`).
**Q: How long did it take?** One 24-hour hackathon, solo.
