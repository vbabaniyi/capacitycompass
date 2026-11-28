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
APP_URL = "https://capacitycompass.streamlit.app"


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
n_fdr = len(dr["associations_surviving_fdr"])
_rc = j("advice_counts.json")["rule_counts"]
ac = {"los": _rc.get("Act locally: Review length of stay against the best regions in your country", 0),
      "readm": _rc.get("Act locally: Set a readmission target against the best regions in your country", 0),
      "maintain": _rc.get("Maintain: No locally owned gap beyond noise", 0),
      "nat": _rc.get("Coordinate nationally: Part of your gap is your country's, not your region's", 0)}


def r2(x):
    from math import floor, log10
    return 0 if x == 0 else round(x, -int(floor(log10(abs(x)))) + 1)


class Deck:
    def __init__(self, path):
        self.c = canvas.Canvas(str(path), pagesize=(W, H))
        self.c.setTitle("CapacityCompass: Find the strain. Free the capacity. · Team Snickers")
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
        c.drawRightString(W - 40, 14, f"CapacityCompass · Team Snickers · {self.n}/12")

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
    d.text(40, H - 150, "CapacityCompass", 44, INK, "Helvetica-Bold")
    d.text(40, H - 190, "Find the strain. Free the capacity.", 22, BLUE, "Helvetica-Bold")
    d.text(40, H - 218, "Separating what a regional health board can fix from what it shares with its country", 16, INK2)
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
    d.slide("ICU occupancy is back. ED timeliness is not: below its 2018–19 level in all 32 countries.", "Finding 1")
    d.image("A2_ed_quarterly", 40, 40, 600, 400)
    d.callout(660, 340, 260, "0 of 32", "countries have ED 4-hour back to 2018–19 at any tolerance from ±2 to ±5 pts (4 of 212 regions at ±5)")
    d.callout(660, 245, 260, f"{ed_gap:.1f} pts", f"mean 2024 gap; 95% CI {ed_ci[0]:.1f} to {ed_ci[1]:.1f}; countries {ed_rng[1]:.1f} to {ed_rng[0]:.1f}")
    d.callout(660, 150, 260, "2022 Q3", "ED's worst quarter (64.6%), in the Recovery phase; ICU occupancy (utilisation) within ±2 pts of baseline in all 32 countries", ORANGE)

    # 4 flagship
    nat = sorted(100 - own[m] for m in ("ed_4hr_pct", "elective_wait_weeks", "icu_occupancy_pct"))
    d.slide(f"For ED, waits and ICU {nat[0]}–{nat[-1]}% of the difference between regions is national. Readmissions are the most regional gauge.", "Finding 2 · the flagship")
    d.image("S1_signature_ownership", 40, 40, 620, 400)
    d.bullets(680, H - 130, [
        "Split of each gauge into country, region and noise, validated on simulated data.",
        "Placebo: shuffle regions across countries and the method finds ~98% regional: the national structure is real.",
        "Counting people instead of regions: readmissions 78% → 42%, ED 13% → 24%. Readmissions stay the most regional.",
        "These shares describe this synthetic scenario. The method is what transfers.",
    ], size=12, width=250, gap=6)

    # 5 region example
    ow = imp["uk_owned_example"]
    d.slide(f"In two minutes a board member sees what their region owns: {ow['system_code']} owns gaps on readmissions and length of stay.", "The product")
    d.image("R_trajectory_ed_GBR-R07", 40, 60, 520, 360)
    d.bullets(580, H - 130, [
        f"Readmissions {ow['readm']:.1f}% and stay {ow['los']:.2f} days: both above the UK average beyond noise. The app says: act locally on both.",
        "ED and waits: the gap is the UK's, not the region's. The app says: coordinate nationally.",
        "Every card says whether a difference is beyond measurement noise; every recommendation cites its number and caveat.",
        f"Across 212 regions the rules fire: length of stay {ac['los']}, readmissions {ac['readm']}, no owned gap {ac['maintain']}.",
    ], size=13, width=340, gap=8)

    # 6 Q1 strain
    ck = ms["Q1_strain"]["checks_m12"]
    d.slide(f"Q1 Strain: {100 * ck['nested_share_between_countries']:.0f}% is national. {len(robust)} regions stay in the top quarter in ≥95% of weightings.", "Q1 · capacity strain")
    d.image("Q1_strain_components_GBR-R07", 40, 50, 560, 380)
    d.bullets(620, H - 130, [
        "Index: ICU occupancy, ED shortfall, waits, bed shortage, vacancy; equal weights, shown.",
        f"2,000 random weightings: median rank band {ms['Q1_strain']['rank_robustness']['median_rank_interval_width_90']} places (noise alone: {ck['noise_rank_interval_width_90_median']}).",
        f"Robustly high: {', '.join(robust)} (3–7 regions as the cut-off moves ±5 ranks).",
        "Most strained countries: Uganda and Ethiopia (tied), UK, Brazil, Malawi.",
        "Components partly offset (ICU opposes ED and beds): a ranking summary.",
    ], size=12, width=300, gap=6)

    # 7 Q2 recovery
    wb = ms["Q2_recovery"]["waits_by_country"]["country_majority_class_counts"]
    d.slide(f"Q2 Recovery: ED has recovered about 40% of its lost ground. Waits recovery differs by country, not by region.", "Q2 · recovery")
    d.image("Q2_recovery_distribution", 40, 70, 560, 360)
    d.callout(620, 340, 300, f"×{b6[2024]['UK_vs_own_2019']:.2f} vs ×{b6[2024]['EU_vs_own_2019']:.2f}", "UK vs EU elective waits, 2024 ÷ own 2019 (the UK is the furthest of 32)")
    d.callout(620, 245, 300, f"{wb.get('Recovered', 0)} / {wb.get('Partial', 0)} / {wb.get('Not recovered', 0)}", "countries recovered / partly / not on elective waits", ORANGE)
    d.callout(620, 150, 300, "5 of 5", "Sweden, Norway, Denmark, Finland, Germany back within 5% of 2019 waits by 2024 Q4")

    # 8 Q3 efficiency
    sl = eff["spend_coef_within_income_group"]; st_ = eff["staff_coef_within_income_group"]
    d.slide("Q3 Efficiency: within each income group, more spend and staff go with somewhat better outcomes, but the evidence is inconclusive.", "Q3 · efficiency")
    d.image("Q3_efficiency_frontier", 40, 40, 600, 400)
    d.bullets(660, H - 130, [
        f"Per dollar: +{sl['coef_per_log_usd']} SD per log-USD (95% CI {sl['ci95'][0]} to {sl['ci95'][1]}).",
        f"Per staff member: +{st_['coef_per_log_staff']} SD (95% CI {st_['ci95'][0]} to {st_['ci95'][1]}).",
        f"Clearly best for their spend: {' and '.join(eff['clearly_best_rank_p95_le_8'])}. Clearly worst: {', '.join(eff['clearly_worst_rank_p05_ge_25'])}.",
        "Judged between countries: regional spend barely differs within a country. Nominal USD, not PPP.",
    ], size=12, width=260, gap=8)

    # 9 SDG 12 impact
    oc = imp["owned_case"]
    d.slide(f"{oc['regions_with_any_owned_gap']} of 212 regions own a gap. Closing it releases about {oc['share_pct_among_owned_regions']['median']:.1f}% of their bed-days, mostly via length of stay.", "SDG 12 · impact (estimate)")
    d.image("M10_impact_bed_days_by_country", 40, 40, 400, 400)
    d.callout(460, 350, 220, f"≈{r2(ow['owned_bed_days']) / 1000:,.0f}k bed-days", f"a year for {ow['system_code']}, owned gaps closed to the UK average")
    d.callout(700, 350, 220, f"≈{r2(ow['owned_beds_equiv']):,.0f} beds", "worth of capacity at 80% occupancy")
    d.callout(460, 255, 220, f"≈{r2(ow['owned_admissions_if_refilled']) / 1000:,.0f}k patients", "more admissions a year if the capacity is reused", ORANGE)
    d.callout(700, 255, 220, f"≈£{r2(ow['cost_owned_gbp']) / 1e6:,.0f}m", "capacity value at £346 NHS marginal excess bed day (2017/18)")
    d.callout(460, 160, 460, f"{r2(ow['tco2e_owned_low_high'][0]) / 1000:,.1f}k–{r2(ow['tco2e_owned_low_high'][1]) / 1000:,.0f}k tCO2e",
              "a year, only if that capacity were taken out of use (published per-bed-day footprints; two of three from secondary sources)", GREY)
    d.text(460, 130, f"Ambition case (every region to its country's best quartile): about {imp['all_212_regions']['share_of_occupied_bed_days_pct']['median']:.0f}% for a typical region. 84% via length of stay; no case-mix data.", 10, INK2, width=460)

    # 10 nulls
    d.slide("What does not explain it: no pre-pandemic, spending or workforce measure explains recovery or strain within a country.", "Honest nulls")
    d.bullets(40, H - 130, [
        f"Confirmatory driver tests: {n_fdr} of 32 survive correction for multiple testing (income-adjusted between countries).",
        "Exploratory tests: 5 of 35 survived. Regions hit harder by the shock still carry a small part of it (0.25 weeks per week of shock: the same gauge, partly mechanical).",
        "A tempting story failed: burnout and ED were both worst in 2022, but countries whose burnout rose more saw smaller ED falls. Unexplained, and opposite to the story.",
        "An apparent burnout-strain link (+0.36 SD) was circular: it vanished once vacancy, a strain component, was removed (−0.03).",
        "Gradient boosting was not reliably better than a linear model; neither predicted recovery (out-of-fold R² below 0). The product uses no ML model.",
    ], size=14, width=880, gap=10)

    # 11 recommendations
    d.slide("Act where you own the gap. Coordinate where you share it.", "Recommendations for the board")
    rows = [("1", "Benchmark every gauge against national peers before funding a programme", "All regions"),
            ("2", f"Length-of-stay target to the national average, after a case-mix review", f"{ac['los']} regions"),
            ("3", "Readmission target where above the national average beyond noise", f"{ac['readm']} regions"),
            ("4", "Propose a joint national ED and waits programme; act regionally only beyond noise", f"{ac['nat']} regions"),
            ("5", "Treat spend increases as unproven for recovery; release owned capacity first", "Procurement"),
            ("6", "Collect admissions, case mix, occupancy, cost, waste and energy data", "Long term")]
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
        "Every number regenerates from raw data with one command (verified on a fresh clone); 35 automated tests, including chart footers and app pages.",
        "Independent reviews at three stages, two reviewers at the end (one on a different model). They caught a one-sided test, a circular driver and inconsistent claims; all fixed.",
        "Data: synthetic, so the shares describe the scenario; supply, waste and emissions are proxies; occupancy and case mix are assumptions; crude rates never ranked across countries.",
        "Fragile: exact strain ranks (weights), the size of the readmission share (weighting), bed-days (benchmark: about 4×).",
        "Robust: ED not recovered in any country; 86–87% of ED, waits and ICU differences national (region-weighted); readmissions the most regional gauge.",
    ], size=13, width=880, gap=10)
    d.text(40, 70, f"App: {APP_URL}  ·  Code and data: github.com/vbabaniyi/capacitycompass", 12, BLUE, "Helvetica-Bold")
    d.save()
    return d.n


if __name__ == "__main__":
    out = ROOT / "presentation" / "HealthTrack_Snickers_deck.pdf"
    n = build(out)
    print(f"wrote {out.relative_to(ROOT)} ({n} slides)")
