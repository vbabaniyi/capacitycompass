"""Mission 5: the 14 required analyses (brief section 5). Every number in reports/required_analyses.md is
generated here; every chart goes through charts.finish() (footer enforced).
Conventions: "overall" = unweighted mean over regions (D009); a country value = mean of its regions;
group values (EU, other high income) = mean over the group's regions. Pandemic phases as labelled in date.csv
unless stated; "2018-19 baseline" used where the brief's comparison is to the pre-pandemic level (D010)."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import statsmodels.formula.api as smf

from .charts import BLUE, CONTEXT, CONTEXT_DARK, INK2, ORANGE, AQUA, SERIES, finish, phase_bands, quarter_axis, repel, save
from .config import ARTIFACTS, PHASES, REPORTS
from .data import performance_panel, workforce_panel

RNG = np.random.default_rng(20261128)
NORDIC_DEU = ["Sweden", "Norway", "Denmark", "Finland", "Germany"]
UK = "United Kingdom"


def boot_mean_diff(df, a_mask, b_mask, col, b=2000):
    """Country-cluster bootstrap CI for mean(col | a) - mean(col | b)."""
    ids = df.country_id.unique()
    g = {c: df[df.country_id == c] for c in ids}
    out = []
    for _ in range(b):
        s = pd.concat([g[c] for c in RNG.choice(ids, len(ids))], ignore_index=True)
        out.append(s.loc[a_mask(s), col].mean() - s.loc[b_mask(s), col].mean())
    return [round(float(np.percentile(out, 2.5)), 2), round(float(np.percentile(out, 97.5)), 2)]


def qlabels(df):
    return df.sort_values("date_id").year_quarter.unique().tolist()


# ---------------- A. Pandemic shock in acute care ----------------
def a1_icu(pp):
    ph = pp.groupby("pandemic_phase").icu_occupancy_pct.mean().reindex(PHASES)
    c = pp[pp.pandemic_phase.isin(["Pre-Pandemic", "Acute Pandemic"])].groupby(["country_name", "pandemic_phase"]).icu_occupancy_pct.mean().unstack()
    c["change"] = c["Acute Pandemic"] - c["Pre-Pandemic"]
    c = c.sort_values("change")
    ci = boot_mean_diff(pp, lambda d: d.pandemic_phase == "Acute Pandemic", lambda d: d.pandemic_phase == "Pre-Pandemic", "icu_occupancy_pct")
    base1819 = pp[pp.year.isin([2018, 2019])].icu_occupancy_pct.mean()
    res = {"pre": round(ph["Pre-Pandemic"], 1), "acute": round(ph["Acute Pandemic"], 1),
           "change": round(ph["Acute Pandemic"] - ph["Pre-Pandemic"], 1), "change_ci95": ci,
           "change_vs_2018_19": round(ph["Acute Pandemic"] - base1819, 1),
           "country_change_min": [c.index[0], round(c.change.iloc[0], 1)], "country_change_max": [c.index[-1], round(c.change.iloc[-1], 1)],
           "countries_rising": int((c.change > 0).sum()), "country_change_median": round(c.change.median(), 1),
           "by_phase": ph.round(1).to_dict(), "by_country": c.round(1).reset_index().to_dict("records")}
    fig = go.Figure()
    for _, row in c.iterrows():
        fig.add_trace(go.Scatter(x=[row["Pre-Pandemic"], row["Acute Pandemic"]], y=[row.name] * 2, mode="lines",
                                 line=dict(color=CONTEXT, width=2), showlegend=False, hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=c["Pre-Pandemic"], y=c.index, mode="markers", name="Pre-Pandemic", marker=dict(color=CONTEXT_DARK, size=9),
                             hovertemplate="%{y}: %{x:.1f}%<extra>Pre-Pandemic</extra>"))
    fig.add_trace(go.Scatter(x=c["Acute Pandemic"], y=c.index, mode="markers", name="Acute Pandemic", marker=dict(color=BLUE, size=9),
                             hovertemplate="%{y}: %{x:.1f}%<extra>Acute Pandemic</extra>"))
    fig.update_xaxes(title="ICU occupancy, % of ICU beds occupied (mean of quarters)", ticksuffix="%")
    finish(fig, f"ICU occupancy rose {res['change']} points in the acute pandemic, in every country",
           f"Pre-Pandemic (2018 Q1–2020 Q1) vs Acute Pandemic (2020 Q2–2021 Q3); {res['pre']}% → {res['acute']}% across 212 regions",
           note=f"Mean of region-quarters; country = mean of its regions. 95% CI for the overall change {ci[0]} to {ci[1]} pts (bootstrap over 32 countries).",
           height=820)
    res["figure"] = save(fig, "A1_icu_by_country")
    return res


def a2_ed(pp):
    q = pp.groupby(["date_id", "year_quarter"]).ed_4hr_pct.mean().reset_index().sort_values("date_id")
    base = pp[pp.year.isin([2018, 2019])].ed_4hr_pct.mean()
    lo = q.loc[q.ed_4hr_pct.idxmin()]
    q["qoq"] = q.ed_4hr_pct.diff()
    big = q.loc[q.qoq.idxmin()]
    cq = pp.groupby(["country_name", "date_id"]).ed_4hr_pct.mean().unstack()
    worst_c = cq.idxmin(axis=1).map(dict(zip(q.date_id, q.year_quarter))).value_counts()
    last = q.iloc[-1]
    y24 = q[q.year_quarter.str.startswith("2024")]
    slope24 = np.polyfit(range(4), y24.ed_4hr_pct, 1)[0]
    res = {"baseline_2018_19": round(base, 1), "lowest_quarter": lo.year_quarter, "lowest_value": round(lo.ed_4hr_pct, 1),
           "drop_vs_baseline": round(lo.ed_4hr_pct - base, 1),
           "largest_qoq_fall_quarter": big.year_quarter, "largest_qoq_fall": round(big.qoq, 1),
           "acute_2020Q2": round(q.set_index("year_quarter").ed_4hr_pct["2020 Q2"], 1),
           "latest_2024Q4": round(last.ed_4hr_pct, 1), "latest_gap": round(last.ed_4hr_pct - base, 1),
           "slope_2024_pts_per_quarter": round(slope24, 2),
           "countries_worst_quarter_in_2022": int(worst_c[worst_c.index.str.startswith("2022")].sum()),
           "worst_quarter_counts": worst_c.to_dict(), "quarterly": q[["year_quarter", "ed_4hr_pct"]].round(2).to_dict("records")}
    fig = go.Figure()
    lab2id = dict(zip(q.year_quarter, q.date_id))
    for cn in cq.index:
        fig.add_trace(go.Scatter(x=cq.columns, y=cq.loc[cn].values, mode="lines", line=dict(color=CONTEXT, width=1),
                                 opacity=0.6, showlegend=False, customdata=q.year_quarter, hovertemplate=f"{cn} %{{customdata}}: %{{y:.1f}}%<extra></extra>"))
    fig.add_trace(go.Scatter(x=q.date_id, y=q.ed_4hr_pct, mode="lines+markers", name="Mean of 212 regions",
                             line=dict(color=BLUE, width=3), marker=dict(size=6), customdata=q.year_quarter,
                             hovertemplate="%{customdata}: %{y:.1f}%<extra>mean</extra>"))
    fig.add_trace(go.Scatter(x=[None], y=[None], mode="lines", line=dict(color=CONTEXT, width=1), name="32 country means"))
    fig.add_hline(y=base, line=dict(color=INK2, dash="dot", width=1))
    fig.add_annotation(x=1, y=base, text=f"2018–19 baseline {base:.1f}%", showarrow=False, yshift=10, xanchor="left", font=dict(color=INK2))
    fig.add_annotation(x=lab2id[lo.year_quarter], y=lo.ed_4hr_pct, text=f"Lowest: {lo.year_quarter}, {lo.ed_4hr_pct:.1f}%", showarrow=True, arrowhead=0, ay=45)
    fig.add_annotation(x=lab2id["2020 Q2"], y=res["acute_2020Q2"], text=f"2020 Q2: {res['acute_2020Q2']}%, up", showarrow=True, arrowhead=0, ax=-70, ay=-28)
    phase_bands(fig)
    quarter_axis(fig)
    fig.update_yaxes(title="ED patients seen within 4 hours, %", ticksuffix="%")
    finish(fig, f"ED 4-hour performance hit its low in {lo.year_quarter}, in the Recovery phase, not the acute pandemic",
           f"Quarterly mean across 212 regions (blue) and 32 country means (grey), 2018 Q1–2024 Q4",
           note=f"Largest quarter-on-quarter fall: {big.year_quarter} ({big.qoq:.1f} pts). Worst quarter falls in 2022 for {res['countries_worst_quarter_in_2022']} of 32 countries. In 2024 Q4 the mean is {abs(res['latest_gap'])} pts below baseline.")
    res["figure"] = save(fig, "A2_ed_quarterly")
    return res


def _return_quarter(series, lab, hi, peak_id):
    """First quarter after the peak from which every later value is <= hi."""
    for d in range(int(peak_id) + 1, 29):
        if (series.loc[d:] <= hi).all():
            return lab[d]
    return None


def a3_resp(pp):
    """'Returned' rule: first quarter after the peak from which every later quarter stays at or below the top of a
    tolerance band = 2018-19 mean + 3 SD of the eight 2018-19 quarterly means. The strict rule (2018-19 maximum) is
    also reported because it is sensitive to 0.01-pt excursions."""
    q = pp.groupby(["date_id", "year_quarter"]).respiratory_illness_pct.mean().reset_index().sort_values("date_id")
    lab = dict(zip(q.date_id, q.year_quarter))
    qs = q.set_index("date_id").respiratory_illness_pct
    pre = qs.loc[1:8]
    band_hi = pre.mean() + 3 * pre.std()
    peak_id = qs.idxmax()
    ret = _return_quarter(qs, lab, band_hi, peak_id)
    ret_strict = _return_quarter(qs, lab, pre.max(), peak_id)
    ph = pp.groupby("pandemic_phase").respiratory_illness_pct.mean().reindex(PHASES)
    cq = pp.groupby(["country_name", "date_id"]).respiratory_illness_pct.mean().unstack()
    cret = {}
    for cn, srs in cq.iterrows():
        pr = srs.loc[1:8]
        cret[cn] = _return_quarter(srs, lab, pr.mean() + 3 * pr.std(), srs.idxmax())
    cr = pd.Series(cret)
    res = {"pre_2018_19_mean": round(pre.mean(), 2), "band_top": round(band_hi, 2), "pre_quarterly_range": [round(pre.min(), 2), round(pre.max(), 2)],
           "peak_quarter": lab[peak_id], "peak_value": round(qs.max(), 2), "returned_quarter": ret, "returned_quarter_strict_max_rule": ret_strict,
           "by_phase": ph.round(2).to_dict(), "countries_returned": int(cr.notna().sum()),
           "country_return_quarters": cr.value_counts().sort_index().to_dict(), "countries_not_returned": cr[cr.isna()].index.tolist(),
           "latest_2024Q4": round(qs.iloc[-1], 2)}
    fig = go.Figure()
    fig.add_hrect(y0=pre.mean() - 3 * pre.std(), y1=band_hi, fillcolor="#e7e7e7", opacity=0.7, line_width=0, layer="below")
    fig.add_annotation(x=1, y=band_hi, text="2018–19 level (mean ± 3 SD of quarterly means)", showarrow=False, yshift=10, xanchor="left", font=dict(color=INK2))
    fig.add_trace(go.Scatter(x=q.date_id, y=q.respiratory_illness_pct, mode="lines+markers", line=dict(color=BLUE, width=3),
                             customdata=q.year_quarter, hovertemplate="%{customdata}: %{y:.2f}%<extra></extra>", showlegend=False))
    fig.add_annotation(x=peak_id, y=qs.max(), text=f"Peak {lab[peak_id]}: {qs.max():.2f}%", ay=-30, arrowhead=0)
    if ret:
        rid = {v: k for k, v in lab.items()}[ret]
        fig.add_annotation(x=rid, y=qs[rid], text=f"Back to 2018–19 level from {ret}", ay=45, arrowhead=0)
    phase_bands(fig)
    quarter_axis(fig)
    fig.update_yaxes(title="Population with a recorded respiratory consultation in the quarter, %", ticksuffix="%")
    finish(fig, f"Respiratory illness peaked in {lab[peak_id]} and was back to its 2018–19 level from {ret}",
           "Quarterly mean across 212 regions, 2018 Q1–2024 Q4 (includes COVID-19)",
           note=f"'Back' = every later quarter at or below {band_hi:.2f}% (2018–19 mean + 3 SD). On the strict rule (never above the 2018–19 max {pre.max():.2f}%) the answer is {ret_strict}. {res['countries_returned']} of 32 countries back by the band rule. Recorded consultations, not prevalence.")
    res["figure"] = save(fig, "A3_respiratory")
    return res


# ---------------- B. Elective backlog and recovery ----------------
def b4_waits(pp):
    y = pp[pp.year.isin([2019, 2021])].groupby(["country_name", "year"]).elective_wait_weeks.mean().unstack()
    y["change"] = y[2021] - y[2019]
    y["ratio"] = y[2021] / y[2019]
    y = y.sort_values("change")
    ov = pp[pp.year.isin([2019, 2021])].groupby("year").elective_wait_weeks.mean()
    ci = boot_mean_diff(pp, lambda d: d.year == 2021, lambda d: d.year == 2019, "elective_wait_weeks")
    med_c, med_r = y.change.median(), y.ratio.median()
    within1 = int(((y.change - med_c).abs() <= 1).sum())
    within10 = int(((y.ratio / med_r - 1).abs() <= 0.10).sum())
    # natural grouping: sort ratios and find gaps
    res = {"overall_2019": round(ov[2019], 1), "overall_2021": round(ov[2021], 1), "change": round(ov[2021] - ov[2019], 1), "change_ci95": ci,
           "ratio": round(ov[2021] / ov[2019], 2),
           "country_change_range": [[y.index[0], round(y.change.iloc[0], 1)], [y.index[-1], round(y.change.iloc[-1], 1)]],
           "country_ratio_range": [round(y.ratio.min(), 2), round(y.ratio.max(), 2)],
           "median_country_change": round(med_c, 1), "countries_within_1wk_of_median_change": within1,
           "median_country_ratio": round(med_r, 2), "countries_within_10pct_of_median_ratio": within10,
           "countries_within_1wk_of_median": y.index[(y.change - med_c).abs() <= 1].tolist(),
           "by_country": y.round(2).reset_index().to_dict("records")}
    fig = go.Figure()
    inside = (y.change - med_c).abs() <= 1
    fig.add_vrect(x0=med_c - 1, x1=med_c + 1, fillcolor="#e7e7e7", opacity=0.6, line_width=0, layer="below")
    fig.add_trace(go.Bar(y=y.index, x=y.change, orientation="h", marker=dict(color=[BLUE if i else CONTEXT_DARK for i in inside]),
                         customdata=np.c_[y[2019], y[2021], y.ratio], showlegend=False,
                         hovertemplate="%{y}: %{customdata[0]:.1f} → %{customdata[1]:.1f} wk (+%{x:.1f}, ×%{customdata[2]:.2f})<extra></extra>"))
    fig.add_annotation(x=med_c, y=1.0, yref="paper", text=f"Median +{med_c:.1f} wk ± 1 wk: {within1} countries (blue)", showarrow=False, yanchor="bottom", yshift=6, font=dict(color=INK2))
    fig.update_xaxes(title="Change in median elective wait, 2019 → 2021 (weeks)")
    finish(fig, f"Elective waits rose {res['change']} weeks from 2019 to 2021; {within1} of 32 countries moved within a week of the median",
           f"Annual mean of quarterly median waits, {res['overall_2019']} → {res['overall_2021']} weeks across 212 regions (×{res['ratio']})",
           note=f"'Similar amount' = within ±1 week of the median country change (+{med_c:.1f} wk); in relative terms {within10} of 32 are within ±10% of the median ratio (×{med_r:.2f}). Overall change 95% CI {ci[0]} to {ci[1]} wk.",
           height=820)
    res["figure"] = save(fig, "B4_waits_2019_2021")
    return res


def b5_nordic(pp):
    d = pp[pp.country_name.isin(NORDIC_DEU)]
    q = d[d.year >= 2022].groupby(["country_name", "date_id", "year_quarter"]).elective_wait_weeks.mean().reset_index()
    b19 = d[d.year == 2019].groupby("country_name").elective_wait_weeks.mean()
    p21 = d[d.year == 2021].groupby("country_name").elective_wait_weeks.mean()
    last = q[q.year_quarter == "2024 Q4"].set_index("country_name").elective_wait_weeks
    first = q[q.year_quarter == "2022 Q1"].set_index("country_name").elective_wait_weeks
    tab = pd.DataFrame({"2019": b19, "2021": p21, "2022 Q1": first, "2024 Q4": last})
    tab["2024Q4_vs_2019_ratio"] = tab["2024 Q4"] / tab["2019"]
    tab["share_of_2019_21_rise_unwound"] = (tab["2021"] - tab["2024 Q4"]) / (tab["2021"] - tab["2019"])
    res = {"table": tab.round(2).reset_index().rename(columns={"index": "country"}).to_dict("records"),
           "quarterly": q.round(2).to_dict("records"),
           "closest_to_2019": tab["2024Q4_vs_2019_ratio"].idxmin(), "furthest_from_2019": tab["2024Q4_vs_2019_ratio"].idxmax()}
    fig = go.Figure()
    order = tab.sort_values("2024Q4_vs_2019_ratio").index
    cols = {c: (SERIES + [CONTEXT_DARK, INK2])[i] for i, c in enumerate(NORDIC_DEU)}
    ends = {}
    for cn in order:
        s_ = q[q.country_name == cn]
        idx = s_.elective_wait_weeks.values / b19[cn]
        ends[cn] = idx[-1]
        fig.add_trace(go.Scatter(x=s_.date_id, y=idx, mode="lines+markers", name=cn, line=dict(width=2, color=cols[cn]),
                                 marker=dict(size=7, symbol=["circle", "square", "diamond", "triangle-up", "x"][NORDIC_DEU.index(cn)]),
                                 customdata=np.c_[s_.elective_wait_weeks, s_.year_quarter], hovertemplate=f"{cn} %{{customdata[1]}}: %{{customdata[0]:.1f}} wk (×%{{y:.2f}} of 2019)<extra></extra>"))
    names = list(ends); ys = repel([ends[n] for n in names], 0.035)
    for n, yv in zip(names, ys):
        fig.add_annotation(x=28, y=yv, text=f"{n} ×{ends[n]:.2f}", xanchor="left", showarrow=False, xshift=10, font=dict(color=INK2, size=11))
    fig.add_hline(y=1, line=dict(color=INK2, dash="dot", width=1))
    fig.update_yaxes(title="Median elective wait, multiple of country's 2019 level")
    fig.update_xaxes(tickvals=list(range(17, 29)), ticktext=[f"{2022 + (d - 17) // 4} Q{(d - 17) % 4 + 1}" for d in range(17, 29)], tickangle=-45, range=[16.5, 28.5])
    within5 = int((tab["2024Q4_vs_2019_ratio"].sub(1).abs() <= 0.05).sum())
    qi = d[d.year >= 2023].groupby(["country_name", "date_id"]).elective_wait_weeks.mean().unstack().div(b19, axis=0)
    res["qoq_change_sd_2023_24"] = round(float(qi.diff(axis=1).stack().std()), 3)
    res["countries_within_5pct_of_2019_in_2024Q4"] = within5
    res["ratio_2022Q1_range"] = [round((tab["2022 Q1"] / tab["2019"]).min(), 2), round((tab["2022 Q1"] / tab["2019"]).max(), 2)]
    lead = "all five countries" if within5 == 5 else f"{within5} of the 5 countries"
    finish(fig, f"By 2024 Q4, {lead} had waits within 5% of their 2019 level; Germany started furthest behind",
           "Sweden, Norway, Denmark, Finland, Germany: quarterly median wait, 2022 Q1–2024 Q4, indexed to each country's 2019 mean",
           note=f"2022 Q1 range ×{res['ratio_2022Q1_range'][0]}–×{res['ratio_2022Q1_range'][1]}. Quarter-on-quarter changes in 2023–24 have SD {res['qoq_change_sd_2023_24']}, so 2024 Q4 differences of a few hundredths are noise. Weeks on hover and in the report table.",
           right=150)
    res["figure"] = save(fig, "B5_nordic_germany_waits")
    return res


def b6_uk_waits(pp):
    yr = pp.assign(grp=np.where(pp.country_name == UK, "UK", np.where(pp.is_eu_member, "EU", None))).dropna(subset=["grp"])
    t = yr.groupby(["year", "grp"]).elective_wait_weeks.mean().unstack()
    t["UK_vs_own_2019"] = t.UK / t.loc[2019, "UK"]
    t["EU_vs_own_2019"] = t.EU / t.loc[2019, "EU"]
    t["UK_minus_EU_wk"] = t.UK - t.EU
    t["UK_over_EU"] = t.UK / t.EU
    res = {"table": t.round(2).reset_index().to_dict("records")}
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=t.index, y=t.UK, name="United Kingdom (12 regions)", mode="lines+markers+text", line=dict(color=BLUE, width=3),
                             marker=dict(size=8), text=[f"{v:.1f}" for v in t.UK], textposition="top center", textfont=dict(color=INK2),
                             hovertemplate="UK %{x}: %{y:.1f} wk<extra></extra>"))
    fig.add_trace(go.Scatter(x=t.index, y=t.EU, name="EU members (10 countries, 80 regions)", mode="lines+markers+text", line=dict(color=ORANGE, width=3),
                             marker=dict(size=8, symbol="square"), text=[f"{v:.1f}" for v in t.EU], textposition="bottom center", textfont=dict(color=INK2),
                             hovertemplate="EU %{x}: %{y:.1f} wk<extra></extra>"))
    fig.add_hline(y=t.loc[2019, "UK"], line=dict(color=BLUE, dash="dot", width=1))
    fig.add_annotation(x=2018.2, y=t.loc[2019, "UK"], text=f"UK 2019: {t.loc[2019, 'UK']:.1f} wk", showarrow=False, yshift=-12, font=dict(color=INK2))
    fig.update_yaxes(title="Median elective wait, weeks (annual mean)", rangemode="tozero")
    fig.update_xaxes(dtick=1)
    finish(fig, f"In 2024 UK waits were ×{t.loc[2024, 'UK_vs_own_2019']:.2f} its 2019 level; the EU was ×{t.loc[2024, 'EU_vs_own_2019']:.2f}",
           "United Kingdom vs EU members, annual mean of quarterly median waits, 2018–2024",
           note="EU = mean over the 80 regions of the 10 EU members in the dataset (8 regions each, so equal country weight).")
    res["figure"] = save(fig, "B6_uk_vs_eu_waits")
    return res


# ---------------- C. Health spending ----------------
def c7_spend(pp):
    yr = pp.assign(grp=np.where(pp.country_name == UK, "UK", np.where(pp.is_eu_member, "EU", None))).dropna(subset=["grp"])
    whole = yr.groupby("grp").health_spend_per_capita_usd.mean()
    t = yr.groupby(["year", "grp"]).health_spend_per_capita_usd.mean().unstack()
    t["UK_minus_EU"] = t.UK - t.EU
    t["UK_over_EU"] = t.UK / t.EU
    eu_c = yr[yr.grp == "EU"].groupby("country_name").health_spend_per_capita_usd.mean().sort_values()
    res = {"whole_period": {"UK": round(whole.UK), "EU": round(whole.EU), "UK_minus_EU": round(whole.UK - whole.EU), "UK_over_EU": round(whole.UK / whole.EU, 3)},
           "table": t.round(3).reset_index().to_dict("records"),
           "uk_growth_2018_24": round(t.loc[2024, "UK"] / t.loc[2018, "UK"] - 1, 3), "eu_growth_2018_24": round(t.loc[2024, "EU"] / t.loc[2018, "EU"] - 1, 3),
           "eu_country_range": [[eu_c.index[0], round(eu_c.iloc[0])], [eu_c.index[-1], round(eu_c.iloc[-1])]],
           "uk_rank_among_eu_plus_uk": int((eu_c > whole.UK).sum()) + 1}
    fig = go.Figure()
    fig.add_trace(go.Bar(x=t.index - 0.2, y=t.UK, width=0.38, name="United Kingdom", marker_color=BLUE,
                         hovertemplate="UK %{x:.0f}: $%{y:,.0f}<extra></extra>"))
    fig.add_trace(go.Bar(x=t.index + 0.2, y=t.EU, width=0.38, name="EU members", marker_color=ORANGE,
                         hovertemplate="EU %{x:.0f}: $%{y:,.0f}<extra></extra>"))
    for yv in t.index:
        fig.add_annotation(x=yv, y=max(t.loc[yv, "UK"], t.loc[yv, "EU"]), text=f"{t.loc[yv, 'UK_over_EU']:.2f}×", showarrow=False, yshift=12, font=dict(color=INK2, size=11))
    fig.update_yaxes(title="Health spend per person per year, USD (nominal)", tickprefix="$", tickformat=",")
    fig.update_xaxes(dtick=1)
    fig.update_layout(bargap=0.15)
    finish(fig, f"UK spend per person averaged ${res['whole_period']['UK']:,} vs ${res['whole_period']['EU']:,} for EU members (×{res['whole_period']['UK_over_EU']:.2f})",
           "Whole-period (2018–2024) and yearly means; labels show UK ÷ EU",
           note="Current health spending per capita, nominal USD, not PPP-adjusted. EU = 80 regions of 10 EU members.")
    res["figure"] = save(fig, "C7_uk_vs_eu_spend")
    return res


# ---------------- D. Workforce ----------------
def d8_burnout(ww):
    y = ww.groupby("survey_year").burnout_index.agg(["mean", "std", "count"])
    y["ci_lo"] = y["mean"] - 1.96 * y["std"] / np.sqrt(y["count"])
    y["ci_hi"] = y["mean"] + 1.96 * y["std"] / np.sqrt(y["count"])
    pk = y["mean"].idxmax()
    cpk = ww.groupby(["country_name", "survey_year"]).burnout_index.mean().unstack().idxmax(axis=1).value_counts()
    res = {"by_year": y["mean"].round(2).to_dict(), "peak_year": int(pk), "peak": round(y.loc[pk, "mean"], 1),
           "rise_2018_to_peak": round(y.loc[pk, "mean"] - y.loc[2018, "mean"], 1), "fall_peak_to_2024": round(y.loc[2024, "mean"] - y.loc[pk, "mean"], 1),
           "countries_peaking_in_peak_year": int(cpk.get(pk, 0)), "country_peak_year_counts": {int(k): int(v) for k, v in cpk.items()}}
    fig = go.Figure()
    fig.add_trace(go.Bar(x=y.index, y=y["mean"], marker_color=[BLUE if i == pk else CONTEXT_DARK for i in y.index],
                         text=[f"{v:.1f}" for v in y["mean"]], textposition="outside", textfont=dict(color=INK2),
                         error_y=dict(type="data", symmetric=False, array=y.ci_hi - y["mean"], arrayminus=y["mean"] - y.ci_lo, color=INK2, thickness=1),
                         hovertemplate="%{x}: %{y:.1f}<extra></extra>", showlegend=False))
    fig.update_yaxes(title="Staff burnout index (0 = none, 100 = severe), mean of regions", range=[0, 85])
    fig.update_xaxes(dtick=1)
    finish(fig, f"Staff burnout peaked in {pk} at {res['peak']}, {res['rise_2018_to_peak']} points above 2018",
           "Annual staff survey (Q4 fieldwork), mean of 212 regions, 2018–2024",
           note=f"Error bars: ±1.96 SE across regions (regions within a country are correlated, so these understate uncertainty). {res['countries_peaking_in_peak_year']} of 32 countries peak in {pk}.")
    res["figure"] = save(fig, "D8_burnout_by_year")
    return res


def d9_vac_burn(ww):
    w = ww.copy()
    m = smf.ols("burnout_index ~ vacancy_rate_pct", w).fit(cov_type="cluster", cov_kwds={"groups": w.country_id})
    fe = smf.ols("burnout_index ~ vacancy_rate_pct + C(system_id) + C(survey_year)", w).fit(cov_type="cluster", cov_kwds={"groups": w.country_id})
    w["vac_wr"] = w.vacancy_rate_pct - w.groupby("system_id").vacancy_rate_pct.transform("mean")
    w["burn_wr"] = w.burnout_index - w.groupby("system_id").burnout_index.transform("mean")
    by_year = {int(y): round(float(g.vacancy_rate_pct.corr(g.burnout_index)), 2) for y, g in w.groupby("survey_year")}
    res = {"n": len(w), "pooled_r": round(float(w.vacancy_rate_pct.corr(w.burnout_index)), 2),
           "pooled_slope": round(m.params.vacancy_rate_pct, 2), "pooled_slope_ci95": [round(v, 2) for v in m.conf_int().loc["vacancy_rate_pct"]],
           "within_region_r": round(float(w.vac_wr.corr(w.burn_wr)), 2),
           "twfe_slope": round(fe.params.vacancy_rate_pct, 2), "twfe_slope_ci95": [round(v, 2) for v in fe.conf_int().loc["vacancy_rate_pct"]],
           "r_by_year": by_year}
    fig = go.Figure()
    yrs = sorted(w.survey_year.unique())
    for y in yrs:
        g = w[w.survey_year == y]
        hl = y in (2018, 2022)
        fig.add_trace(go.Scatter(x=g.vacancy_rate_pct, y=g.burnout_index, mode="markers", name=str(y),
                                 marker=dict(size=7 if hl else 5, color=BLUE if y == 2022 else (ORANGE if y == 2018 else CONTEXT),
                                             line=dict(color="#ffffff", width=1)), opacity=0.9 if hl else 0.55,
                                 showlegend=hl, customdata=g.system_code, hovertemplate="%{customdata} " + str(y) + ": vacancy %{x:.1f}%, burnout %{y:.1f}<extra></extra>"))
    xs = np.linspace(w.vacancy_rate_pct.min(), w.vacancy_rate_pct.max(), 50)
    fig.add_trace(go.Scatter(x=xs, y=m.params.Intercept + m.params.vacancy_rate_pct * xs, mode="lines", name="Pooled fit",
                             line=dict(color=INK2, width=2, dash="dash"), hoverinfo="skip"))
    fig.update_xaxes(title="Funded clinical posts vacant at survey date, %", ticksuffix="%")
    fig.update_yaxes(title="Staff burnout index (0–100)")
    finish(fig, f"Higher vacancy goes with higher burnout (r = {res['pooled_r']}), and the link holds within regions over time",
           f"All 1,484 region-survey years, 2018–2024 (2018 orange, 2022 blue, other years grey)",
           note=f"Pooled slope {res['pooled_slope']} burnout pts per vacancy pt (95% CI {res['pooled_slope_ci95'][0]}–{res['pooled_slope_ci95'][1]}, country-clustered). Net of region and year effects: {res['twfe_slope']} ({res['twfe_slope_ci95'][0]}–{res['twfe_slope_ci95'][1]}). Association, not cause.")
    res["figure"] = save(fig, "D9_vacancy_vs_burnout")
    return res


def d10_uk_vac(ww):
    w = ww.assign(grp=np.where(ww.country_name == UK, "UK", np.where(ww.is_eu_member, "EU", None))).dropna(subset=["grp"])
    t = w.groupby(["survey_year", "grp"]).vacancy_rate_pct.mean().unstack()
    t["UK_minus_EU"] = t.UK - t.EU
    whole = w.groupby("grp").vacancy_rate_pct.mean()
    res = {"whole_period": {"UK": round(whole.UK, 1), "EU": round(whole.EU, 1), "UK_minus_EU": round(whole.UK - whole.EU, 1)},
           "table": t.round(2).reset_index().to_dict("records"), "years_uk_above_eu": int((t.UK_minus_EU > 0).sum()),
           "uk_peak_year": int(t.UK.idxmax()), "uk_peak": round(t.UK.max(), 1)}
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=t.index, y=t.UK, name="United Kingdom", mode="lines+markers+text", line=dict(color=BLUE, width=3), marker=dict(size=8),
                             text=[f"{v:.1f}" for v in t.UK], textposition="top center", textfont=dict(color=INK2), hovertemplate="UK %{x}: %{y:.1f}%<extra></extra>"))
    fig.add_trace(go.Scatter(x=t.index, y=t.EU, name="EU members", mode="lines+markers+text", line=dict(color=ORANGE, width=3), marker=dict(size=8, symbol="square"),
                             text=[f"{v:.1f}" for v in t.EU], textposition="bottom center", textfont=dict(color=INK2), hovertemplate="EU %{x}: %{y:.1f}%<extra></extra>"))
    fig.update_yaxes(title="Funded clinical posts vacant, %", ticksuffix="%", rangemode="tozero")
    fig.update_xaxes(dtick=1)
    finish(fig, f"UK vacancy rates were above EU members' in {res['years_uk_above_eu']} of 7 years (whole-period {res['whole_period']['UK']}% vs {res['whole_period']['EU']}%)",
           "Annual staff survey, mean of regions: UK (12) vs EU members (80), 2018–2024",
           note="Vacancy = funded clinical posts vacant at survey date (Q4).")
    res["figure"] = save(fig, "D10_uk_vs_eu_vacancy")
    return res


def d11_uk_burn(ww):
    w = ww.assign(grp=np.where(ww.country_name == UK, "UK", np.where(ww.income_group == "High income", "Other high income", None))).dropna(subset=["grp"])
    t = w.groupby(["survey_year", "grp"]).burnout_index.mean().unstack()
    ch = {g: {"2022": round(t.loc[2022, g], 1), "2023": round(t.loc[2023, g], 1), "2024": round(t.loc[2024, g], 1),
              "change_2022_24": round(t.loc[2024, g] - t.loc[2022, g], 1), "change_2022_23": round(t.loc[2023, g] - t.loc[2022, g], 1)} for g in t.columns}
    # country-level distribution of 2022->24 change among other high-income countries
    oc = w[w.grp == "Other high income"].groupby(["country_name", "survey_year"]).burnout_index.mean().unstack()
    oc_ch = (oc[2024] - oc[2022]).sort_values()
    uk_ch = ch["UK"]["change_2022_24"]
    res = {"changes": ch, "uk_minus_other_change": round(uk_ch - ch["Other high income"]["change_2022_24"], 1),
           "other_country_change_range": [[oc_ch.index[0], round(oc_ch.iloc[0], 1)], [oc_ch.index[-1], round(oc_ch.iloc[-1], 1)]],
           "uk_rank_smallest_fall": int((oc_ch < uk_ch).sum()) + 1, "n_other": len(oc_ch),
           "table": t.round(2).reset_index().to_dict("records")}
    s = pd.concat([oc_ch, pd.Series({UK: uk_ch})]).sort_values()
    fig = go.Figure(go.Bar(y=s.index, x=s.values, orientation="h", marker_color=[BLUE if i == UK else CONTEXT_DARK for i in s.index],
                           text=[f"{v:+.1f}" for v in s.values], textposition="outside", textfont=dict(color=INK2),
                           hovertemplate="%{y}: %{x:+.1f} pts<extra></extra>", showlegend=False))
    fig.add_vline(x=ch["Other high income"]["change_2022_24"], line=dict(color=INK2, dash="dot", width=1))
    fig.update_xaxes(title="Change in burnout index, 2022 → 2024 (points)")
    finish(fig, f"UK burnout changed {uk_ch:+.1f} pts after 2022 vs {ch['Other high income']['change_2022_24']:+.1f} for other high-income countries",
           f"2022 → 2024 change in mean burnout index, UK (blue) vs 18 other high-income countries; dotted line = other high-income mean",
           note=f"UK ranks {res['uk_rank_smallest_fall']} of {res['n_other'] + 1} (1 = largest fall). Other high income = mean over their regions.",
           height=640)
    res["figure"] = save(fig, "D11_uk_burnout_change")
    return res


# ---------------- E. Long-running disease trends ----------------
def _trend_by_group(pp, col, grp):
    t = pp.groupby(["year", grp])[col].mean().unstack()
    slopes = {g: round(float(np.polyfit(t.index, t[g], 1)[0]), 3) for g in t.columns}
    ch = (t.loc[2024] - t.loc[2018]).round(3).to_dict()
    rel = ((t.loc[2024] / t.loc[2018] - 1)).round(3).to_dict()
    return t, slopes, ch, rel


def _trend_fig(t, title, sub, ytitle, note, name, suffix=""):
    fig = go.Figure()
    order = t.loc[2024].sort_values(ascending=False).index
    for i, g in enumerate(order):
        fig.add_trace(go.Scatter(x=t.index, y=t[g], mode="lines+markers", name=g, line=dict(width=2, color=(SERIES + [CONTEXT_DARK, INK2, "#6a4ce2"])[i % 6]),
                                 marker=dict(size=6, symbol=["circle", "square", "diamond", "triangle-up", "x", "cross"][i % 6]),
                                 hovertemplate=f"{g} %{{x}}: %{{y:.2f}}{suffix}<extra></extra>", showlegend=False))
        fig.add_annotation(x=2024, y=t.loc[2024, g], text=g.replace(" Region", "").replace("Region of the ", ""), xanchor="left", xshift=8, showarrow=False, font=dict(color=INK2, size=11))
    fig.update_xaxes(tickvals=list(range(2018, 2025)), range=[2017.7, 2025.6])
    fig.update_yaxes(title=ytitle)
    finish(fig, title, sub, note=note, width=900)
    return save(fig, name)


def e12_cardio(pp):
    t, s, ch, rel = _trend_by_group(pp, "cardiovascular_prevalence_pct", "who_region")
    rising = [g for g, v in s.items() if v > 0]
    res = {"slopes_pts_per_year": s, "change_2018_24": ch, "relative_change": rel, "n_rising": len(rising), "by_year": t.round(3).reset_index().to_dict("records")}
    res["figure"] = _trend_fig(t, ("Recorded cardiovascular prevalence rose in all six WHO regions, 2018–2024" if len(rising) == 6 else f"Recorded cardiovascular prevalence rose in {len(rising)} of 6 WHO regions, 2018–2024"),
                               "Mean of regions by WHO region, annual; % of population with recorded cardiovascular disease",
                               "Cardiovascular prevalence, % of population (crude)",
                               "Crude all-age rate, not age-standardised: older populations show higher values, so compare trends, not levels. Eastern Mediterranean = Egypt only; South-East Asia = India only.",
                               "E12_cardiovascular_who", "%")
    return res


def e13_diabetes(pp):
    t, s, ch, rel = _trend_by_group(pp, "diabetes_prevalence_pct", "who_region")
    rising = [g for g, v in s.items() if v > 0]
    res = {"slopes_pts_per_year": s, "change_2018_24": ch, "relative_change": rel, "n_rising": len(rising), "by_year": t.round(3).reset_index().to_dict("records"),
           "level_2024_range": [t.loc[2024].idxmin(), round(t.loc[2024].min(), 2), t.loc[2024].idxmax(), round(t.loc[2024].max(), 2)]}
    res["figure"] = _trend_fig(t, ("Diabetes prevalence rose in all six WHO regions, by similar amounts; levels differ far more than trends" if len(rising) == 6 else f"Diabetes prevalence rose in {len(rising)} of 6 WHO regions"),
                               "Mean of regions by WHO region, annual; % of adults aged 20–79 with diabetes",
                               "Diabetes prevalence, % of adults 20–79 (age-adjusted)",
                               "Age-adjusted comparative prevalence: the one disease measure here that is comparable across countries. Eastern Mediterranean = Egypt only; South-East Asia = India only.",
                               "E13_diabetes_who", "%")
    return res


def e14_cancer(pp):
    d = pp[pp.income_group.isin(["High income", "Low income"])]
    t, s, ch, rel = _trend_by_group(d, "cancer_incidence_per_100k", "income_group")
    ratio = (t["High income"] / t["Low income"]).round(2)
    res = {"slopes_per_100k_per_year": s, "change_2018_24": ch, "relative_change": rel, "hi_over_li_ratio_by_year": ratio.to_dict(),
           "by_year": t.round(1).reset_index().to_dict("records"),
           "hi_2024": round(t.loc[2024, "High income"], 1), "li_2024": round(t.loc[2024, "Low income"], 1)}
    fig = go.Figure()
    for g, c, sym in [("High income", BLUE, "circle"), ("Low income", ORANGE, "square")]:
        fig.add_trace(go.Scatter(x=t.index, y=t[g], mode="lines+markers+text", name=g, line=dict(color=c, width=3), marker=dict(size=8, symbol=sym),
                                 text=[f"{v:.0f}" if yv in (2018, 2024) else "" for yv, v in zip(t.index, t[g])], textposition="top center",
                                 textfont=dict(color=INK2), hovertemplate=f"{g} %{{x}}: %{{y:.1f}} per 100k<extra></extra>"))
    fig.update_yaxes(title="Recorded new cancer diagnoses per 100,000 per year (crude)", rangemode="tozero")
    fig.update_xaxes(dtick=1)
    finish(fig, f"Recorded cancer incidence is {ratio.loc[2024]:.1f}× higher in high-income countries, and that gap mostly measures diagnosis, not disease",
           "High-income (19 countries, 160 regions) vs low-income (4 countries, 16 regions), annual mean of regions",
           note="'Recorded' = diagnosed and reported. Low recorded incidence can reflect limited screening, diagnosis and registries, and younger populations (crude, not age-standardised), not less cancer.")
    res["figure"] = save(fig, "E14_cancer_income")
    return res


def run():
    pp, ww = performance_panel(), workforce_panel()
    return {"A1": a1_icu(pp), "A2": a2_ed(pp), "A3": a3_resp(pp), "B4": b4_waits(pp), "B5": b5_nordic(pp), "B6": b6_uk_waits(pp),
            "C7": c7_spend(pp), "D8": d8_burnout(ww), "D9": d9_vac_burn(ww), "D10": d10_uk_vac(ww), "D11": d11_uk_burn(ww),
            "E12": e12_cardio(pp), "E13": e13_diabetes(pp), "E14": e14_cancer(pp)}


def main():
    res = run()
    (ARTIFACTS / "required_analyses.json").write_text(json.dumps(res, indent=2, default=str))
    for k, v in res.items():
        print(k, {kk: vv for kk, vv in v.items() if kk not in ("by_country", "quarterly", "table", "by_year", "by_phase")})


if __name__ == "__main__":
    main()
