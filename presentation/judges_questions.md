# Likely judges' questions, with evidence-backed answers

All numbers *in this scenario*. File references point to the evidence.

## On the data and the brief's measurement traps
**Q: The data is synthetic. Isn't your "national vs regional" finding just how the generator was built?**
Partly, yes, and I say so. The *recovery gap since 2019* being national is true by design: the scenario applies
pandemic shocks per country, and I present that as context, not a discovery. The flagship is about 2024 *levels*, where
regions do carry their own offsets (ED regional SD 2.8 points, stable year to year, split-half r 0.93). The transferable
product is the method: any authority can run the same decomposition on its own panel. (`reports/research_strategy.md`, `review/m03_review_resolution.md`)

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
Read directly from published sources, never invented: 45 kg CO2e per acute bed-day (Prasad et al., Int J Life Cycle
Assess 2022, paper read); 37.9 kg (Townsend et al., BMJ Innovations 2025, via the publisher's release); 125 kg as an upper
bound (whole-NHS footprint, Tennison 2021 via Desmond 2023); WHO hazardous waste 0.2–0.5 kg per bed per day; NHS excess
bed day £346 (2017/18) and US hospital expense USD 3,297 per adjusted inpatient day (2024). (`configs/environmental_factors.yaml`)

## On causation and statistics
**Q: Are you claiming that shorter stays don't cause more readmissions?**
No. I report an association: regions with shorter stays than their national peers do not have higher readmissions
(+0.13 points per standard deviation of stay, CI −0.06 to +0.31). That bounds the trade-off in this data; it isn't a
trial. Hence the recommendation to keep readmissions as a guardrail metric.

**Q: How do you know the 91% isn't noise?**
It is noise-corrected. I estimate country, region and quarterly noise variance separately; the estimator recovers known
values on simulated panels (tested in `tests/test_variance.py`). The 95% CI is 81–100%, and it is 81–91% in each of
2022, 2023 and 2024. The caveat is weighting: per person rather than per region it is about 42%, still the highest gauge.

**Q: Regions within a country aren't independent. Did you account for that?**
Yes. Every CI bootstraps over the 32 countries, and every regression clusters by country. Headline counts are in
countries (0 of 32), not regions.

**Q: You ran a lot of tests. How many false positives?**
I corrected for that with Benjamini–Hochberg. In the drivers analysis 0 of 32 associations survive. In discovery, 5 of 35
survived, and none of them is used as a headline.

**Q: Your strain index: how sensitive is it to the weights?**
Very, for exact ranks: across 2,000 random weightings the median region moves within a 93-place band. That's why I show
tiers, and only name the 5 regions that stay in the top quarter under every weighting. Measurement noise alone moves
ranks far less (18 places). Strain is 86% national.

**Q: Why didn't you use machine learning?**
I tested it. Gradient boosting never beat a linear model under country-grouped cross-validation, and recovery was
unpredictable for both (out-of-fold R² below zero). Adding it would add complexity without value. (`artifacts/drivers_summary.json`)

## On the recommendations
**Q: 296,000 bed-days for one region sounds large. How sure are you?**
It is an estimate with stated assumptions: occupancy (not in the data) between 70 and 90%, and the benchmark. Against
the national average instead of the best regions, the typical region's figure drops from 5% to 1.2% of bed-days, so the
range for GBR-R10 is 67,000 to 333,000. There's also no case-mix data, so part of a length-of-stay gap may be sicker patients.

**Q: Why should a board act on readmissions if length of stay gives more bed-days?**
Both matter. Length of stay gives 84% of the bed-days. Readmissions are where regions differ most from their national
peers, so they are the clearest sign of something the region itself is doing differently. The app shows both per region.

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
