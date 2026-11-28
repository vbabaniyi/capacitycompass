# Live demo guide (90 seconds) and demo video plan

## Before the session
1. Open the deployed app URL in a fresh browser tab; check the Board briefing loads (it is cached after first load).
2. Pre-open `Your region` with GBR-R07 (URL `.../region?region=...` is shareable after selecting it once).
3. Have the deck PDF open in a second window as the fallback.
4. Offline fallback: `.venv/Scripts/python.exe -m streamlit run app/Home.py` locally (no internet needed; data is in the repo).

## 90-second demo path
| Time | Action | Say |
|---|---|---|
| 0:00 | **Board briefing**: point at the five metric cards, then the signature chart | "ED is back in 0 of 32 countries; readmissions are 91% the region's own." |
| 0:20 | Click **Your region** (GBR-R07 preselected) | "A board member picks their region." |
| 0:30 | Point at the three dials, then the own-vs-shared cards (grey = within noise) | "Coloured arrows are differences the region owns; grey ones are noise." |
| 0:45 | Scroll to **What to do** | "Each recommendation cites its number and its caveat." |
| 0:60 | Move the **occupancy** slider to 0.90, switch benchmark to **National average** | "The estimate is live: the benchmark is the board's choice." |
| 0:75 | Switch region to SWE-R06 | "A Swedish region owns no gap beyond noise: the advice is to maintain and coordinate nationally." |
| 0:90 | Back to the deck | |

## Demo video (brief: under 10 MB, MP4/MOV/MKV)
- Record the 90-second path above at 1280×720 with any screen recorder (Windows: Win+Alt+R via Xbox Game Bar; or OBS).
- Compress if needed: `ffmpeg -i demo.mp4 -vcodec libx264 -crf 30 -preset slow -vf scale=1280:-2 -an demo_small.mp4`
  (no audio track keeps it small; add a voice-over only if under 10 MB).
- Check the size before submitting (`dir demo_small.mp4` / `ls -lh`).
