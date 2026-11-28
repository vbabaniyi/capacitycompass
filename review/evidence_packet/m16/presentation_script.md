# Presentation script (target 8 min 30 s; hard limit 10 min)

Word-for-word, about 1,000 words: ~7.5 min of speech at 135 words a minute, ~8.5 min with pauses and transitions. Times are cumulative. **Bold** = say slowly.
Slide numbers match `HealthTrack_Snickers_deck.pdf`. Every number here is in the deck and the app.

---

### Slide 1 · Title (0:00 – 0:20)
Good morning. I'm Victor Babaniyi, Team Snickers. I spent this hackathon as an operations analyst for a regional
health authority board, and I want to give that board one idea it can use on Monday: **separate what your region owns
from what it shares with its country.** One reminder before I start: the data is synthetic, so every number I give
you is "in this scenario".

### Slide 2 · The problem (0:20 – 1:05)
A board looks at a dashboard: ED four-hour performance, elective waits, ICU occupancy, readmissions, length of stay.
Every one of those gauges mixes three things. The pandemic everyone shared. The country the region sits in. And the
region itself. The dashboard cannot tell them apart. So boards fund regional catch-up programmes for problems that are
national, and they miss the problems that really are theirs. The SDG 12 question, cut avoidable resource use, has the
same trap: wasted bed-days are only actionable where the region owns the gap. The brief asked three questions:
strain, recovery and efficiency. I answered all three for every one of the 212 regions, but through that lens.

### Slide 3 · Finding 1 (1:05 – 1:55)
First, the context. **Demand has normalised. Throughput has not.** ICU occupancy, the pandemic headline, is back near
its 2018–19 level. But ED four-hour performance is below its 2018–19 level in **all 32 countries**. Not most. All.
By between 5.8 and 16.1 points; on average 9.7, with a confidence interval of 8.9 to 10.5. And look at the timing:
ED actually *improved* in the first pandemic quarter, and hit its worst point in 2022 Q3, during "recovery". A board
watching ICU would think the crisis is over. Throughput says it isn't.

### Slide 4 · The flagship (1:55 – 3:05)
So whose problem is that ED gap? Here is the core of my work. For each gauge I split the differences between regions
into the part that comes from the country and the part that belongs to the region, with measurement noise removed.
I checked the method on simulated data where I knew the answer, and it recovered it.
For ED, waits and ICU, **86 to 87% of the difference between regions is national.** Only 13 to 14% is the region's own.
But readmissions are the reverse: **91% of the difference is the region's own.** Length of stay is almost entirely national.
If you weight regions by population, readmissions drop to 42%, but they are still the most regional gauge of the five.
This tells a board where its own effort can move the needle, and where it can't.

### Slide 5 · The product (3:05 – 3:50)
That becomes the app. A board member picks their region. Take GBR-R10, the median UK region. Readmissions 12.6%
against 12.1% for the best regions in the UK. Length of stay 7.10 days against 6.72. ED and waits: that gap is the
UK's, not the region's, so the advice is to coordinate nationally. Every card says whether the region's difference is
beyond measurement noise or not, and every recommendation cites the number it rests on.

### Slide 6 · Q1 Strain (3:50 – 4:30)
Question one, strain. I built the index the brief specified: ICU occupancy, ED shortfall, waits, bed shortage and
vacancies, with the weights shown. Eighty-six per cent of strain is national. And I tested 2,000 random weightings:
exact ranks move a lot with the weights, so I only call out the regions that are high-strain under every weighting.
There are **five**: two in Brazil, one in the UK, one in Ethiopia, one in Uganda.

### Slide 7 · Q2 Recovery (4:30 – 5:10)
Question two, recovery, against each region's own baseline. ED has recovered about 40% of its lost ground, and no
region is back. Elective waits tell regions apart: 53 recovered, 63 partly, 96 not. The UK stands out: its 2024 waits
are **1.99 times its own 2019 level**, against 1.29 for EU members. Meanwhile Sweden, Norway, Denmark, Finland and
Germany are all back within 5%.

### Slide 8 · Q3 Efficiency (5:10 – 5:45)
Question three, efficiency. Within a country, spend per head barely differs between regions, so I compared countries,
within their income group, and left length of stay out because it is structural. More spending is only weakly
associated with shorter waits and fewer readmissions, and the confidence interval includes zero. New Zealand,
Finland and Sweden get the most for their spend; France, Italy and Brazil the least. Spending was not associated with recovery at all.

### Slide 9 · SDG 12 impact (5:45 – 6:50)
Now the sustainability lever. There is no waste or emissions data, so I measured avoidable bed use honestly, as a
proxy: length of stay and readmissions above the best regions *in the same country*. A typical region would release
**about 5% of its bed-days**, 84% of it through length of stay. For GBR-R10 that is roughly **296,000 bed-days a year**,
about a thousand beds' worth. In a strained system that capacity gets reused, so the real benefit is **44,000 more
admissions a year**, worth about **£102 million** at the NHS marginal bed-day cost. Carbon only falls if beds actually
close. I show that range, 11 to 37 thousand tonnes, from published sources, but as a condition, not a promise.

### Slide 10 · Honest nulls (6:50 – 7:25)
What doesn't explain any of this? I tested 32 associations: pre-pandemic load, spending, vacancies, burnout. **None**
survives correction for multiple testing. One tempting story was that burnout drove the ED collapse, because both
peaked in 2022. It's wrong: countries where burnout rose more had *smaller* ED falls. And machine learning never beat a
simple linear model, so the product uses none. There is no early-warning signal here; watch the gauges directly.

### Slide 11 · Recommendations (7:25 – 8:05)
So, for the board. One: benchmark every gauge against your national peers before funding any programme. Two and
three: set length-of-stay and readmission targets against the best regions in your own country, after a case-mix
review. Four: coordinate nationally on ED and waits. Five: before buying capacity, release your own. Six: collect
admissions, case-mix, occupancy and cost data, because each one replaces an assumption I had to make.

### Slide 12 · Close (8:05 – 8:30)
Every number you've heard regenerates from the raw data with one command, with 33 automated tests, and two independent
reviews that caught and fixed real errors in my own work. **Act where you own the gap; coordinate where you share it.**
Thank you. I'm happy to take questions, or to open any region in the app.

---
## Timing plan
- Rehearse to 8:30. If running long at slide 6, drop the strain-weights sentence; at slide 9, drop the carbon sentence.
- If a judge interrupts with a question on slides 4 or 9, answer from `judges_questions.md` and skip slide 10.
