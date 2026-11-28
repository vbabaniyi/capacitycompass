# Health Track (SDG 12): project facts

Follow the Master Mission (`~/.ai/MASTER_MISSION.md`). The competition brief (`competition/Health Track.docx`,
summarised in `reports/competition_brief.md`) wins on any conflict.

- Domain: healthcare operations; synthetic panel of 212 fictional regions in 32 countries, 2018 Q1 to 2024 Q4.
- Role/audience: operations analyst advising a regional health authority board (procurement, capacity, sustainability).
- Deadline: 2026-11-29 ~04:30 local. Solo: Victor Babaniyi, team Snickers.
- Metric: none (judged). Rubric: Day 1 = relevance, innovation, technical, impact & scalability, UX, pitch.
  Day 2 = 10-minute live talk. No weights given: use equal weights.
- Core outputs: Q1 capacity strain index, Q2 recovery classification, Q3 efficiency frontier, the 14 required
  analyses, SDG 12 proxy impact estimates (bed-days, readmissions, cited environmental factors only).
- Hard rules: every chart carries the footer "Synthetic data: simulated for the Health Track scenario. Not real
  health system performance." Associations only, never causes. Crude rates are not comparable across countries.
  Say "In this scenario" for country results. Never invent environmental factors.
- Never modify `data/raw/` (read-only). Derived data goes to `data/processed/`.

## Stack and commands (Windows; no venv activation needed)
- Python 3.12 venv: `.venv\Scripts\python.exe`
- Full pipeline: `.venv\Scripts\python.exe -m healthtrack.pipeline` (from repo root, `src` on path via pyproject)
- Tests: `.venv\Scripts\python.exe -m pytest`
- App: `.venv\Scripts\python.exe -m streamlit run app/Home.py`

## State files
`PLANS.md` (mission tracker, re-read each session), `DECISIONS.md`, `reports/` (evidence), `artifacts/` (models, tables).
