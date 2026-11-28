# Presentation script (target 8 min 30 s; hard limit 10 min)

Word-for-word. About 920 words: ~6.8 min of speech at 135 words a minute, ~8 min with pauses and transitions (brief target 8–9 min; the margin is for interruptions).
Times are cumulative. **Bold** = say slowly. Slide numbers match `HealthTrack_Snickers_deck.pdf`.

---

### Slide 1 · Title (0:00 – 0:20)
Good morning. I'm Victor Babaniyi, Team Snickers. I worked as an operations analyst for a regional health authority
board, and I want to give that board one idea it can use on Monday: **separate what your region owns from what it shares
with its country.** The data is synthetic, so every number is "in this scenario".

### Slide 2 · The problem (0:20 – 1:00)
A board looks at its dashboard: ED four-hour performance, waits, ICU occupancy, readmissions, length of stay. Every gauge
mixes three things: the pandemic everyone shared, the country the region sits in, and the region itself. The dashboard
can't tell them apart, so boards fund regional catch-up for national problems and miss the problems that are theirs.
SDG 12 has the same trap: wasted bed-days are only actionable where the region owns the gap. I answered the brief's
three questions, strain, recovery and efficiency, for all 212 regions, through that lens.

### Slide 3 · Finding 1 (1:00 – 1:45)
First, the context. **ICU occupancy is back near its 2018–19 level. ED timeliness is not**: it is below its 2018–19
level in **all 32 countries**, at every tolerance I tried. On average by 9.7 points. ED actually improved in the first
pandemic quarter and hit its worst in 2022 Q3, during "recovery". A board watching ICU would think the crisis is over.

### Slide 4 · The flagship (1:45 – 2:55)
So whose problem is that gap? For each gauge I split the differences between regions into the part that comes from the
country, the part that belongs to the region, and measurement noise. For ED, waits and ICU, **86 to 87% of the difference
is national.** Readmissions are the reverse, the most regional gauge: 91% when regions are counted equally, 42% when
people are. Two checks: I validated the method on simulated data, and when I shuffle regions across countries at
random, it finds almost no national structure, so what it finds here is real. These shares describe this scenario; the
method is what a real authority would rerun on its own data.

### Slide 5 · The product (2:55 – 3:40)
That becomes the app. Take GBR-R07. Its readmissions, 15.1%, and its length of stay, 7.28 days, are both above the UK
average beyond noise, so the app says: act locally on both. Its ED and waits gaps are the UK's, so the app says:
coordinate nationally. Across all 212 regions, 51 get a length-of-stay target, 56 a readmission target, and 69 own no
gap at all. Every recommendation cites its number and its caveat.

### Slide 6 · Q1 Strain (3:40 – 4:15)
Question one, strain: the index the brief specified, with the weights shown. 86% of strain is national. Exact ranks
move a lot with the weights, so I only name regions that stay in the most-strained quarter in at least 95% of two
thousand random weightings. There are **five**: two in Brazil, one each in the UK, Ethiopia and Uganda.

### Slide 7 · Q2 Recovery (4:15 – 4:55)
Question two, recovery, against each region's own baseline. ED has recovered about 40% of its lost ground, and no
country is back. Elective waits differ between countries, not between regions: 9 countries recovered, 7 partly, 16 not.
The UK's 2024 waits are **1.99 times its own 2019 level**, against 1.29 for EU members, while Sweden, Norway, Denmark,
Finland and Germany are all back within 5%.

### Slide 8 · Q3 Efficiency (4:55 – 5:30)
Question three, efficiency, per dollar and per staff member. Regional spend barely differs inside a country, so I
compared countries within their income group, leaving out length of stay because it is structural. More spend and more
staff go with somewhat better waits and readmissions, but both confidence intervals include zero: inconclusive. With
rank intervals, Finland and New Zealand are clearly among the best for their spend; Brazil, France and South Korea among the worst.

### Slide 9 · SDG 12 impact (5:30 – 6:35)
Now the sustainability lever. There's no waste data, so I measured avoidable bed use as a proxy: length of stay and
readmissions above national peers. **Ninety regions own a gap.** Closing it, only to the national average, releases
about 4.5% of their bed-days, mostly through length of stay. For GBR-R07 that's roughly **210,000 bed-days a year**,
about 710 beds. In a strained system the beds get reused, so the real benefit is **about 30,000 more admissions a year**,
a capacity worth about **£72 million** at the NHS marginal bed-day cost. Carbon only falls if capacity is taken out; I
show that range from published sources, but as a condition, not a promise.

### Slide 10 · Honest nulls (6:35 – 7:15)
What doesn't explain any of this? In the confirmatory tests, no pre-pandemic, spending or workforce measure survives
correction for multiple testing: **zero of 32**. A tempting story was that burnout drove the ED collapse, because both
peaked in 2022. Wrong: countries where burnout rose more had *smaller* ED falls. Gradient boosting was not reliably better
than a linear model, and neither could predict recovery, so the product uses no machine-learning model.

### Slide 11 · Recommendations (7:15 – 7:55)
For the board. One: benchmark every gauge against national peers before funding anything. Two and three: length-of-stay
and readmission targets where you own the gap, after a case-mix review. Four: propose a joint national programme on ED
and waits, and act regionally only where you are worse than your peers. Five: treat spending increases as unproven for
recovery; release your own capacity first. Six: collect admissions, case-mix, occupancy and cost data.

### Slide 12 · Close (7:55 – 8:25)
Every number you've heard regenerates from the raw data with one command, checked on a fresh copy, with 35 automated
tests, and independent reviews that caught and fixed real errors in my own work. **Act where you own the gap; coordinate
where you share it.** Thank you. I'm happy to take questions, or to open any region in the app.

---
## Timing plan
- Rehearse to 8:30. If running long at slide 6, drop the weightings sentence; at slide 9, drop the carbon sentence.
- If a judge interrupts on slides 4 or 9, answer from `judges_questions.md` and shorten slide 10.
