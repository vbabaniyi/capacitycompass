# Decision log

Format: ID · date · decision · why · alternatives.

| ID | Date | Decision | Why | Alternatives considered |
|---|---|---|---|---|
| D001 | 2026-11-28 | Brief is `competition/Health Track.docx`, not `competition/brief.md` as passed to /hackathon | Only brief present | n/a |
| D002 | 2026-11-28 | Deadline = 2026-11-29 ~04:30 local (24 h from start) | Brief placeholder; user confirmed | n/a |
| D003 | 2026-11-28 | Brief's rubric (6 Day-1 + 5 Day-2 criteria) replaces Master Mission's seven criteria; equal provisional weights | Brief wins on conflicts; no weights given | Map onto MM seven (rejected: invents structure) |
| D004 | 2026-11-28 | Compress missions per brief §10 hour plan; mark causal inference, survival, extended ML benchmarking, extensive ablation N/A | Brief explicitly says so; synthetic data cannot support causal claims | Full 20-mission depth (infeasible in 24 h) |
| D005 | 2026-11-28 | Python 3.12 venv, not system 3.15 | Wheel availability; Streamlit Community Cloud support | 3.15 (risk of missing wheels) |
| D006 | 2026-11-28 | Treat `fact_health_performance.csv` as dictionary's `health_performance` table | Same columns and row count | n/a |
| D007 | 2026-11-28 | No external data except cited per-bed-day environmental factors | Brief §6 allows only these | n/a |
| D008 | 2026-11-28 | Claude Code config (agents frontmatter name/description/tools/model; settings.json permissions allow/deny) written from current docs as known; not re-fetched to save time budget | 24 h limit; formats are stable and low-risk | Fetch docs (deferred; revisit if a config fails to load) |
| D009 | 2026-11-28 | "Overall" figures = unweighted mean over regions; population-weighted as sensitivity | Region is the board's decision unit; 75% of regions are high-income but 20% of population, so both views are shown | Population-weighted primary (would be dominated by India/China's 4 regions each) |
| D010 | 2026-11-28 | Pre-pandemic baseline = 2018 Q1-2019 Q4 (8 quarters), not the labelled phase incl. 2020 Q1 | 2020 Q1 already shows onset (ICU 75.0 vs 72.0; waits 10.2 vs 9.0) | Labelled phase (contaminates baseline); used as sensitivity |
| D011 | 2026-11-28 | Shocks and recovery measured as ratios / log changes vs own baseline | Noise is level-proportional (outliers vanish on log scale); e.g. French regions roughly tripled waits from different baselines (12.1→45.2, 9.3→25.4) | Absolute differences (inflate high-baseline regions) |
| D012 | 2026-11-28 | Wastage benchmarks primarily within country (region vs national peers); cross-country/income-group benchmark only as context | LOS is 97% between-country and tracks beds (r=0.90 within high income); income-group benchmark puts most "waste" in Japan/Korea's model of care, not actionable by a regional board | Income-group median as primary (brief's example; kept as sensitivity) |
| D013 | 2026-11-28 | Outlier test = peer residual on noise-matching scale, abs(z)>5; nothing removed | Phase-based MAD test flagged trend, not errors | Remove flagged values (no evidence they are errors) |
| D014 | 2026-11-28 | Associations clustered by country (32 clusters) | Regions within a country share the shock (ICU/ED shock spread within country ≈ noise) | Treat 212 regions as independent (pseudo-replication) |
| D015 | 2026-11-28 | Panel carries both same-year (`wf_*`) and previous-year (`wf_prev_*`) workforce survey values | Q4 fieldwork means same-year values are measured after Q1-Q3; lead-lag claims must use `wf_prev_*` | Same-year only (timing leakage) |
| D016 | 2026-11-28 | Processed data stored as parquet (pyarrow pinned) | Types preserved, fast app loading | CSV (kept as raw format only) |
| D017 | 2026-11-28 | Flagship changed from "recovery illusion" (ICU vs ED, region count) to "Know which part of the gap is yours" (shared/national/regional decomposition) | Critic found one-sided ICU test and pseudo-replication; country-level re-analysis shows gaps are national and readmissions regional | Keep ICU vs ED as headline (demand vs throughput is apples-to-oranges; now context only) |
| D018 | 2026-11-28 | Headline counts stated in countries (n=32), regions secondary; CIs by country bootstrap | Regions within a country share the ICU/ED trajectory | Region counts (inflate breadth) |
| D019 | 2026-11-28 | Wastage lever = readmissions vs national best quartile (primary), national median (sensitivity); LOS excess secondary | Readmission 78% within-country variance; LOS 2% | LOS as primary waste metric |
| D020 | 2026-11-28 | Flagship = "Separate what you share from what you own": nested variance components of 2024 LEVELS (primary) and gaps (context, labelled scenario design) | Critic round 2: gap decomposition restates generator's country-level shocks; level offsets are what a region owns | Gap-only decomposition (superseded) |
| D021 | 2026-11-28 | Variance components via nested ANOVA moments (validated unbiased on 200 simulations), not mixed models | Fast enough for 500 country-bootstrap reps; transparent formulas | statsmodels MixedLM (too slow to bootstrap) |
