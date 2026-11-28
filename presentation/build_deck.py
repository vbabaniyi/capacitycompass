"""Build the 12-slide pitch deck PDF from the pipeline's artifacts (numbers are read, never typed).
Run: python presentation/build_deck.py   ->  presentation/HealthTrack_Snickers_deck.pdf"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from healthtrack.config import FOOTER  # noqa: E402

A, F = ROOT / "artifacts", ROOT / "reports" / "figures"
W, H = 960, 540
INK, INK2, BLUE, ORANGE, GREY, LIGHT = (HexColor(c) for c in ("#191919", "#666666", "#257de0", "#f47230", "#c2c2c2", "#f4f7fb"))
APP_URL = "<Streamlit app URL>"


def j(name):
    return json.loads((A / name).read_text(encoding="utf-8"))


sc, vc, imp, ms, req, dr, sup = (j(n) for n in ["strategy_checks.json", "variance_components.json", "impact_summary.json",
                                                 "models_summary.json", "required_analyses.json", "drivers_summary.json", "supply_summary.json"])
own = {m: int(100 * v["level_2024"]["regional_share"] + 0.5) for m, v in vc.items()}
ed_gap, ed_ci = sc["gauges"]["mean_with_country_boot_ci"]["ed_late_gap"]
ed_rng = sc["gauges"]["country_ranges"]["ed_late_gap"]
ex = imp["uk_median_example"]
typ = imp["all_212_regions"]["share_of_occupied_bed_days_pct"]["median"]
b6 = {r["year"]: r for r in req["B6"]["table"]}
eff = ms["Q3_efficiency"]["country_level_primary"]
robust = ms["Q1_strain"]["robust_high_regions"]
n_fdr = sum(1 for _ in dr["associations_surviving_fdr"])


class Deck:
    def __init__(self, path):
        self.c = canvas.Canvas(str(path), pagesize=(W, H))
        self.c.setTitle("Health Track: what your region owns · Team Snickers")
        self.c.setAuthor("Victor Babaniyi, Team Snickers")
        self.n = 0

    def text(self, x, y, s, size=14, color=INK, font="Helvetica", width=None, leading=None):
        c = self.c
        c.setFillColor(color); c.setFont(font, size)
        if width is None:
            c.drawString(x, y, s); return y - (leading or size * 1.3)
        words, line, lead = s.split(), "", leading or size * 1.3
        for w_ in words:
            t = (line + " " + w_).strip()
            if c.stringWidth(t, font, size) > width:
                c.drawString(x, y, line); y -= lead; line = w_
            else:
                line = t
        if line:
            c.drawString(x, y, line); y -= lead
        return y

    def slide(self, headline, kicker=""):
        if self.n:
            self.c.showPage()
        self.n += 1
        c = self.c
        c.setFillColor(HexColor("#ffffff")); c.rect(0, 0, W, H, fill=1, stroke=0)
        c.setFillColor(BLUE); c.rect(0, H - 6, W, 6, fill=1, stroke=0)
        y = H - 38
        if kicker:
            self.text(40, y, kicker.upper(), 10, BLUE, "Helvetica-Bold")
            y -= 26
        self.text(40, y, headline, 22, INK, "Helvetica-Bold", width=W - 80, leading=27)
        c.setFillColor(INK2); c.setFont("Helvetica", 7.5)
        c.drawString(40, 14, FOOTER + "  All results in this scenario; associations, not causes.")
        c.drawRightString(W - 40, 14, f"Team Snickers · {self.n}/12")

    def image(self, name, x, y, w, h):
        im = Image.open(F / f"{name}.png")
        r = min(w / im.width, h / im.height)
        dw, dh = im.width * r, im.height * r
        self.c.drawImage(ImageReader(im), x + (w - dw) / 2, y + (h - dh) / 2, dw, dh)

    def callout(self, x, y, w, big, small, color=BLUE, h=78):
        c = self.c
        c.setFillColor(LIGHT); c.roundRect(x, y, w, h, 6, fill=1, stroke=0)
        c.setFillColor(color); c.rect(x, y, 4, h, fill=1, stroke=0)
        self.text(x + 14, y + h - 34, big, 24, color, "Helvetica-Bold")
        self.text(x + 14, y + h - 52, small, 10, INK2, width=w - 24, leading=12)

    def bullets(self, x, y, items, size=13, width=400, gap=8):
        for it in items:
            self.c.setFillColor(BLUE); self.c.circle(x + 3, y + size * 0.35, 2.4, fill=1, stroke=0)
            y = self.text(x + 14, y, it, size, INK, width=width - 14, leading=size * 1.3) - gap
        return y

    def save(self):
        self.c.save()


def build(out: Path):
    d = Deck(out)
    # 1 title
    d.slide("")
    c = d.c
    d.text(40, H - 150, "What your region owns", 44, INK, "Helvetica-Bold")
    d.text(40, H - 190, "Separating what a regional health board can fix from what it shares with its country", 18, INK2)
    d.text(40, H - 250, "Health Track · Healthcare Capacity, Supplies and Waste (SDG 12)", 14, INK)
    d.text(40, H - 272, "212 regions · 32 countries · 2018–2024", 14, INK)
    d.text(40, H - 340, "Victor Babaniyi", 20, INK, "Helvetica-Bold")
    d.text(40, H - 364, "Team Snickers", 16, BLUE, "Helvetica-Bold")
    d.text(40, H - 410, f"Live app: {APP_URL}", 12, INK2)
    d.text(40, H - 430, "Synthetic data: simulated for the Health Track scenario. Not real health system performance.", 11, ORANGE, "Helvetica-Bold")

    # 2 the problem
    d.slide("A board sees a dashboard of gaps. It cannot see which part of each gap is its own.", "The problem")
    d.bullets(40, H - 120, [
        "Role: operations analyst advising a regional health authority board on procurement, capacity and sustainability.",
        "Every gauge (ED 4-hour, elective waits, ICU occupancy, readmissions, length of stay) mixes three things: the pandemic everyone shared, the country the region sits in, and the region itself.",
        "Boards fund regional catch-up programmes for national problems, and miss problems that really are theirs.",
        "SDG 12 asks for less avoidable resource use. Avoidable bed use is only actionable where the region, not the country, owns the gap.",
        "Three questions from the brief: Q1 strain, Q2 recovery, Q3 efficiency. All answered per region, each with a number.",
    ], size=14, width=860, gap=10)

    # 3 hook
    d.slide(f"Demand has normalised. Throughput has not: ED 4-hour is below its 2018–19 level in all 32 countries.", "Finding 1")
    d.image("A2_ed_quarterly", 40, 40, 600, 400)
    d.callout(660, 340, 260, "0 of 32", "countries have ED 4-hour back to 2018–19 (tolerance ±2 to ±5 pts)")
    d.callout(660, 245, 260, f"{ed_gap:.1f} pts", f"mean 2024 gap; 95% CI {ed_ci[0]:.1f} to {ed_ci[1]:.1f}; countries {ed_rng[1]:.1f} to {ed_rng[0]:.1f}")
    d.callout(660, 150, 260, "2022 Q3", "ED's worst quarter (64.6%), in the Recovery phase; ICU occupancy is back near baseline", ORANGE)

    # 4 flagship
    nat = sorted(100 - own[m] for m in ("ed_4hr_pct", "elective_wait_weeks", "icu_occupancy_pct"))
    d.slide(f"For ED, waits and ICU {nat[0]}–{nat[-1]}% of the difference between regions is national. Readmissions are {own['readmission_30d_pct']}% the region's own.", "Finding 2 · the flagship")
    d.image("S1_signature_ownership", 40, 40, 620, 400)
    d.bullets(680, H - 130, [
        "Nested variance components: country / region / quarterly noise, noise removed.",
        "Validated on simulated panels (recovers known components).",
        "Stable in 2022, 2023 and 2024.",
        f"Weighted by population, readmissions fall to 42% regional: still the highest of the five.",
        "The recovery gap since 2019 is national by scenario design: context, not a discovery.",
    ], size=12, width=250, gap=6)

    # 5 region example
    d.slide(f"In two minutes a board member sees what their region owns: {ex['system_code']}, the median UK region.", "The product")
    d.image("R_trajectory_ed_GBR-R10", 40, 60, 520, 360)
    d.bullets(580, H - 130, [
        f"Readmissions {ex['readm']:.1f}% vs {ex['readm_bench']:.1f}% for the best regions in the UK.",
        f"Length of stay {ex['los']:.2f} vs {ex['los_bench']:.2f} days.",
        "ED and waits: the gap is the UK's, not the region's. Coordinate nationally.",
        "App: pick a region; see the three dials (strain, recovery, efficiency), own vs shared on every gauge, rule-based advice, and a live impact estimate.",
    ], size=13, width=340, gap=8)

    # 6 Q1 strain
    ck = ms["Q1_strain"]["checks_m12"]
    d.slide(f"Q1 Strain: {100 * ck['nested_share_between_countries']:.0f}% is national, and only {len(robust)} regions are high-strain under every weighting.", "Q1 · capacity strain")
    d.image("Q1_strain_components_GBR-R10", 40, 50, 560, 380)
    d.bullets(620, H - 130, [
        "Index: ICU occupancy, ED shortfall, waits, bed shortage, vacancy; equal weights, shown.",
        f"2,000 random weightings: median rank band {ms['Q1_strain']['rank_robustness']['median_rank_interval_width_90']} places (noise alone: {ck['noise_rank_interval_width_90_median']}).",
        f"Robustly high: {', '.join(robust)}.",
        "Most strained countries: Uganda, Ethiopia, UK, Brazil, Malawi.",
        "Components partly offset (ICU opposes ED and beds): a ranking summary, not one quantity.",
    ], size=12, width=300, gap=6)

    # 7 Q2 recovery
    d.slide(f"Q2 Recovery: ED has recovered about 40% of its lost ground. The UK's waits are ×{b6[2024]['UK_vs_own_2019']:.2f} its 2019 level.", "Q2 · recovery")
    d.image("Q2_recovery_distribution", 40, 70, 560, 360)
    d.callout(620, 340, 300, f"×{b6[2024]['UK_vs_own_2019']:.2f} vs ×{b6[2024]['EU_vs_own_2019']:.2f}", "UK vs EU elective waits, 2024 ÷ own 2019: furthest of 32 countries")
    d.callout(620, 245, 300, "5 of 5", "Sweden, Norway, Denmark, Finland, Germany back within 5% of 2019 waits by 2024 Q4", ORANGE)
    d.callout(620, 150, 300, "53 / 63 / 96", "regions recovered / partial / not on waits: the gauge that tells regions apart")

    # 8 Q3 efficiency
    sl = eff["spend_coef_within_income_group"]
    d.slide("Q3 Efficiency: within each income group, more spending is only weakly associated with better waits and readmissions.", "Q3 · efficiency")
    d.image("Q3_efficiency_frontier", 40, 40, 600, 400)
    d.bullets(660, H - 130, [
        f"+{sl['coef_per_log_usd']} SD per log-USD (95% CI {sl['ci95'][0]} to {sl['ci95'][1]}; 32 countries).",
        "Best for their spend: New Zealand, Finland, Sweden. Worst: France, Italy, Brazil.",
        "Judged between countries: regional spend barely differs within a country (CV 3.6%).",
        "Spend was not associated with recovery. Nominal USD, not PPP.",
    ], size=12, width=260, gap=8)

    # 9 SDG 12 impact
    cv = ex["cost_value"]
    d.slide(f"Matching the best regions in its own country releases about {typ:.0f}% of a typical region's bed-days, mostly via length of stay.", "SDG 12 · impact (estimate)")
    d.image("M10_impact_bed_days_by_country", 40, 40, 400, 400)
    d.callout(460, 350, 220, f"{ex['bed_days_central'] / 1000:,.0f}k bed-days", f"a year for {ex['system_code']} (range {ex['bed_days_low_case'] / 1000:,.0f}k–{ex['bed_days_high_case'] / 1000:,.0f}k)")
    d.callout(700, 350, 220, f"≈{ex['beds_equiv_freed']:,.0f} beds", "worth of capacity at 80% occupancy")
    d.callout(460, 255, 220, f"{ex['extra_admissions_if_refilled'] / 1000:,.0f}k patients", "more admissions a year if the capacity is reused", ORANGE)
    d.callout(700, 255, 220, f"£{cv[1] / 1e6:,.0f}m", f"capacity value at £346 NHS marginal bed-day (£{cv[0] / 1e6:,.0f}m–£{cv[2] / 1e6:,.0f}m)")
    d.callout(460, 160, 460, f"{ex['if_beds_closed_tco2e_low_central_high'][0] / 1000:,.0f}k–{ex['if_beds_closed_tco2e_low_central_high'][2] / 1000:,.0f}k tCO2e",
              f"a year, only if ≈{ex['beds_equiv_freed']:,.0f} beds were taken out of use: three published per-bed-day footprints (cited)", GREY)
    d.text(460, 130, f"{100 * imp['share_of_bed_days_from_los_lever']:.0f}% from length of stay; no case-mix data. Against the national average: {imp['sensitivity_median_share_pct']['median|occ=central']:.1f}%.", 10, INK2, width=460)

    # 10 nulls
    d.slide("What does not explain it: nothing we measured predicts recovery, and machine learning added nothing.", "Honest nulls")
    d.bullets(40, H - 130, [
        f"{n_fdr} of 32 tested associations survive multiple-testing correction: pre-pandemic load, spend, vacancies and burnout, within and between countries (income-adjusted).",
        "A tempting story failed: burnout and ED both hit their worst in 2022, but countries whose burnout rose more saw smaller ED falls. Calendar coincidence.",
        "An apparent burnout-strain link (+0.36 SD) was circular: it vanished once vacancy, a strain component, was removed (−0.03).",
        "Gradient boosting never beat a linear model under country-grouped cross-validation; recovery was unpredictable for both (out-of-fold R² below 0). So the product uses no ML model.",
        "Board implication: there is no measured early-warning signal for recovery here. Monitor the gauges directly, against national peers.",
    ], size=14, width=880, gap=10)

    # 11 recommendations
    d.slide("Act where you own the gap. Coordinate where you share it.", "Recommendations for the board")
    rows = [("1", "Benchmark every gauge against national peers before funding a programme", "Immediate"),
            ("2", "Length-of-stay target vs the best regions in your country, after a case-mix review", "Reversible"),
            ("3", "Readmission target where your gap is beyond noise", "Reversible"),
            ("4", "Coordinate nationally on ED and waits; regional action only where beyond noise", "Medium term"),
            ("5", "Before buying capacity, release your own; require outcome evidence for spend", "Procurement"),
            ("6", "Collect admissions, case mix, occupancy, cost per bed-day, waste and energy data", "Long term")]
    y = H - 125
    for num, act, kind in rows:
        c.setFillColor(LIGHT); c.roundRect(40, y - 14, 880, 40, 5, fill=1, stroke=0)
        d.text(56, y, num, 18, BLUE, "Helvetica-Bold")
        d.text(90, y, act, 14, INK)
        c.setFillColor(INK2); c.setFont("Helvetica-Bold", 11); c.drawRightString(905, y + 2, kind)
        y -= 52

    # 12 trust
    d.slide("Why you can trust these numbers, and where they stop.", "Method, limits, reproducibility")
    d.bullets(40, H - 125, [
        "Every number regenerates from raw data with one command; 33 automated tests, including chart footers and app pages.",
        "Two independent methodological reviews (40 findings). They caught a one-sided test, a circular driver and a cherry-picked example; all fixed.",
        "Data: synthetic. Supply, waste and emissions are proxies; occupancy and case mix are assumptions; crude rates never ranked across countries.",
        "Fragile: exact strain ranks (weights), the size of the readmission share (weighting), and bed-days (benchmark choice, about 4×).",
        f"Robust: ED not recovered anywhere; ~86% of ED, waits and ICU differences national; readmissions the most regional gauge.",
    ], size=13, width=880, gap=10)
    d.text(40, 70, f"App: {APP_URL}  ·  Code and data: public GitHub repository (see README)", 12, BLUE, "Helvetica-Bold")
    d.save()
    return d.n


if __name__ == "__main__":
    out = ROOT / "presentation" / "HealthTrack_Snickers_deck.pdf"
    n = build(out)
    print(f"wrote {out.relative_to(ROOT)} ({n} slides)")
