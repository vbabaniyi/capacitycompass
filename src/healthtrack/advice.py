"""Transparent, rule-based recommendations for one region (decision support, not an allocation rule).
Every rule cites the number it rests on. Thresholds are stated here so a board can read and change them.
Wording is associational: 'is higher than', 'would release (estimate)', never 'causes' or 'will'."""
from __future__ import annotations

import math

READM_MIN_GAP_PTS = 0.5    # readmission gap to national best quartile worth a target
LOS_MIN_GAP_DAYS = 0.2     # LOS gap worth a target
NATIONAL_ED_PTS = 3.0      # country mean ED worse than all-region mean by > 3 pts
NATIONAL_WAITS_PCT = 15.0  # country mean waits worse than all-region mean by > 15%
LABEL = {"ed": "ED 4-hour performance", "waits": "elective waits", "icu": "ICU occupancy"}


def _fmt(n):
    return f"{n:,.0f}"


def recommendations(r: dict) -> list[dict]:
    recs = []
    if r["readm_owned"] and r["readm_gap_pts"] >= READM_MIN_GAP_PTS:
        recs.append({"kind": "Act locally", "order": r["bed_days_readm"], "icon": ":material/autorenew:",
                     "headline": "Set a readmission target against the best regions in your country",
                     "evidence": f"30-day readmission {r['readm_2324']:.1f}% (2023–24) vs national best quartile {r['readm_bench']:.1f}% "
                                 f"(gap {r['readm_gap_pts']:.1f} pts, beyond noise). Closing it: about {_fmt(r['readmissions_avoided'])} fewer "
                                 f"readmissions and {_fmt(r['bed_days_readm'])} bed-days a year (estimate, 80% occupancy).",
                     "caveat": "Readmissions above benchmark are not all avoidable; association, not a tested intervention."})
    if r["los_owned"] and r["los_gap_days"] >= LOS_MIN_GAP_DAYS:
        recs.append({"kind": "Act locally", "order": r["bed_days_los"], "icon": ":material/bed:",
                     "headline": "Review length of stay against the best regions in your country",
                     "evidence": f"Average stay {r['los_2324']:.2f} days (2023–24) vs national best quartile {r['los_bench']:.2f} "
                                 f"(gap {r['los_gap_days']:.2f} days, beyond noise): about {_fmt(r['bed_days_los'])} bed-days a year (estimate).",
                     "caveat": "Shorter-stay regions do not show higher readmissions in this scenario (CI −0.06 to +0.31 pts per SD); still monitor readmissions."})
    for g in ["ed", "waits", "icu"]:
        if r[f"{g}_own_beyond_noise"] and r[f"{g}_own_part"] > 0:
            unit = "%" if g == "waits" else " pts"
            recs.append({"kind": "Act locally", "order": 0, "icon": ":material/my_location:",
                         "headline": f"Worse than your national peers beyond noise: {LABEL[g]}",
                         "evidence": f"{abs(r[f'{g}_own_part']):.1f}{unit} worse than your country's regional average "
                                     f"(noise ±{2 * r[f'{g}_own_se']:.1f}{unit}); rank {int(r[f'{g}_own_rank_in_country'])} of "
                                     f"{int(r['n_regions_in_country'])} in your country (1 = worst).",
                         "caveat": "In this scenario about 13–14% of the spread between regions on this gauge is regional. At 2 SE, about 1 region in 40 "
                                   "would be flagged by chance; confirm over two years before acting."})
    nat = []
    if r["ed_national_part"] > NATIONAL_ED_PTS and not (r["ed_own_beyond_noise"] and r["ed_own_part"] > 0):
        nat.append(f"ED 4-hour: your country averages {r['ed_national_part']:.1f} pts worse than all regions")
    if r["waits_national_part"] > NATIONAL_WAITS_PCT and not (r["waits_own_beyond_noise"] and r["waits_own_part"] > 0):
        nat.append(f"elective waits: your country averages {r['waits_national_part']:.0f}% longer than all regions")
    if nat:
        recs.append({"kind": "Coordinate nationally", "order": -1, "icon": ":material/public:",
                     "headline": "Part of your gap is your country's, not your region's",
                     "evidence": "; ".join(nat) + ". Your region is not worse than its national peers on these beyond noise.",
                     "caveat": "A regional catch-up programme is unlikely to outpace the national trajectory: about 86% of the spread is national."})
    if str(r.get("strain_tier", "")).startswith("High (robust)"):
        recs.insert(0, {"kind": "Priority", "order": math.inf, "icon": ":material/priority_high:",
                        "headline": "Robustly high capacity strain",
                        "evidence": f"In the highest-strain quarter in at least 95% of 2,000 random weightings (rank band {int(r['rank_p05'])}–{int(r['rank_p95'])}).",
                        "caveat": "Strain includes bed supply, so it reflects resources as well as performance."})
    def _rec(g, name):
        v = r[f"{g}_recovered_share"]
        if v is None or (isinstance(v, float) and math.isnan(v)):
            return f"{name}: no deterioration to recover"
        if v < 0:
            return f"{name} are worse now than in their worst pandemic phase"
        if v >= 1:
            return f"{name} have recovered all their lost ground"
        return f"{name} have recovered {100 * v:.0f}% of their lost ground"
    headline = ("Recovery: throughput has not returned to 2018–19" if r["throughput_class"] != "Recovered"
                else "Recovery: throughput is back within noise of 2018–19")
    recs.append({"kind": "Monitor", "order": -2, "icon": ":material/monitoring:",
                 "headline": headline,
                 "evidence": f"{_rec('ed', 'ED 4-hour times')}; {_rec('waits', 'elective waits')}; ICU occupancy is at {r['icu_gap']:+.1f} pts vs baseline "
                             f"({r['throughput_class'].lower()}{'' if r['throughput_label_stable'] else ', label sensitive to thresholds'}).",
                 "caveat": "Recovery gaps since 2019 are national by scenario design; track the trend, compare with national peers."})
    if r["los_gap_days"] >= LOS_MIN_GAP_DAYS and not r["los_owned"]:
        recs.append({"kind": "Ambition", "order": -1.5, "icon": ":material/trending_down:",
                     "headline": "Optional ambition: match the best regions in your country on length of stay",
                     "evidence": f"Your stay is not above the national average beyond noise, but the best regions run {r['los_gap_days']:.2f} days shorter: "
                                 f"about {_fmt(r['bed_days_total'])} bed-days a year if you matched them (estimate).",
                     "caveat": "An improvement target, not an owned gap; no case-mix data."})
    if not any(x["kind"] == "Act locally" for x in recs):
        recs.insert(0, {"kind": "Maintain", "order": 0, "icon": ":material/check_circle:",
                        "headline": "No locally owned gap beyond noise",
                        "evidence": "Your region is within noise of, or better than, its national peers on every gauge.",
                        "caveat": "Keep monitoring; national-level gaps may still apply."})
    rank = {"Priority": 0, "Act locally": 1, "Maintain": 1, "Coordinate nationally": 2, "Ambition": 2.5, "Monitor": 3}
    return sorted(recs, key=lambda x: (rank[x["kind"]], -x["order"]))
