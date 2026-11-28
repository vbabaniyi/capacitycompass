"""Figure builders shared by the Streamlit app, the report and the slides. All go through charts.finish()."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from .charts import BLUE, CONTEXT, CONTEXT_DARK, INK2, ORANGE, STATUS, finish, phase_bands, quarter_axis
from .config import ARTIFACTS

METRIC_LABELS = {"readmission_30d_pct": "30-day readmission", "ed_4hr_pct": "ED seen within 4 hours",
                 "elective_wait_weeks": "Elective wait", "icu_occupancy_pct": "ICU occupancy",
                 "avg_length_of_stay_days": "Length of stay"}


def signature_ownership(width=None) -> go.Figure:
    """The flagship: share of the between-region spread (2024 levels) that belongs to the region vs its country."""
    vc = json.loads((ARTIFACTS / "variance_components.json").read_text())
    rows = sorted(((METRIC_LABELS[m], v["level_2024"]["regional_share"], *v["level_2024"]["ci95"]) for m, v in vc.items()), key=lambda t: t[1])
    lab = [r[0] for r in rows]; own = np.array([r[1] for r in rows]) * 100
    lo = np.array([r[2] for r in rows]) * 100; hi = np.array([r[3] for r in rows]) * 100
    fig = go.Figure()
    fig.add_trace(go.Bar(y=lab, x=own, orientation="h", name="Region's own", marker_color=BLUE,
                         error_x=dict(type="data", symmetric=False, array=hi - own, arrayminus=own - lo, color=INK2, thickness=1.2, width=4),
                         text=[f"{int(v + 0.5)}%" for v in own], textposition="inside", insidetextanchor="start", textangle=0, textfont=dict(color="#ffffff"),
                         hovertemplate="%{y}: %{x:.0f}% regional<extra></extra>"))
    fig.add_trace(go.Bar(y=lab, x=100 - own, orientation="h", name="Shared with the country", marker_color=CONTEXT,
                         text=[f"{100 - int(v + 0.5)}%" for v in own], textposition="inside", insidetextanchor="end", textangle=0, textfont=dict(color="#191919"),
                         hovertemplate="%{y}: %{x:.0f}% national<extra></extra>"))
    fig.update_layout(barmode="stack", bargap=0.35)
    fig.update_xaxes(range=[0, 100], ticksuffix="%", title="Share of the difference between regions (2024 levels)")
    return finish(fig, "Readmissions are a region's own problem; ED, waits and ICU are mostly national",
                  "How much of the difference between one region and another belongs to the region itself vs the country it is in; 212 regions, 2024",
                  note="Nested variance components (country / region / quarterly noise), noise removed; bars = regional share with 95% CI "
                       "(bootstrap over countries). Stable in 2022 and 2023. Weighting regions by population lowers the readmission share (to about 42%, raw).",
                  height=500, width=width)


def region_trajectory(panel: pd.DataFrame, system_id: int, col: str, ylab: str, width=None, invert_note="") -> go.Figure:
    r = panel[panel.system_id == system_id].sort_values("date_id")
    c = panel[panel.country_id == r.country_id.iloc[0]].groupby("date_id")[col].mean()
    a = panel.groupby("date_id")[col].mean()
    base = r[r.year.isin([2018, 2019])][col].mean()
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=a.index, y=a.values, name="All 212 regions", mode="lines", line=dict(color=CONTEXT, width=2)))
    fig.add_trace(go.Scatter(x=c.index, y=c.values, name=f"{r.country_name.iloc[0]} (all its regions)", mode="lines", line=dict(color=ORANGE, width=2, dash="dash")))
    fig.add_trace(go.Scatter(x=r.date_id, y=r[col], name=r.system_code.iloc[0], mode="lines+markers", line=dict(color=BLUE, width=3), marker=dict(size=5),
                             customdata=r.year_quarter, hovertemplate="%{customdata}: %{y:.1f}<extra></extra>"))
    fig.add_hline(y=base, line=dict(color=INK2, dash="dot", width=1))
    phase_bands(fig); quarter_axis(fig)
    fig.update_yaxes(title=ylab)
    last = r[col].iloc[-4:].mean()
    return finish(fig, f"{METRIC_LABELS.get(col, col)}: {r.system_code.iloc[0]} vs its country and all regions",
                  f"Quarterly, 2018 Q1–2024 Q4; dotted line = the region's own 2018–19 baseline ({base:.1f}); 2024 mean {last:.1f}",
                  note=invert_note, height=380, width=width)


def strain_components(board: pd.DataFrame, system_id: int, width=None) -> go.Figure:
    r = board.set_index("system_id").loc[system_id]
    peers = board[board.country_id == r.country_id]
    comps = [("z_icu_occupancy", "ICU occupancy"), ("z_ed_shortfall", "ED shortfall"), ("z_elective_wait", "Elective wait"),
             ("z_bed_supply", "Bed shortage"), ("z_vacancy", "Vacancy rate")]
    fig = go.Figure()
    fig.add_trace(go.Bar(x=[c[1] for c in comps], y=[peers[c[0]].mean() for c in comps], name=f"{r.country_name} average", marker_color=CONTEXT_DARK,
                         hovertemplate="%{x}: %{y:+.2f} SD<extra>country average</extra>"))
    fig.add_trace(go.Bar(x=[c[1] for c in comps], y=[r[c[0]] for c in comps], name=r.system_code, marker_color=BLUE,
                         hovertemplate="%{x}: %{y:+.2f} SD<extra>region</extra>"))
    fig.add_hline(y=0, line=dict(color=INK2, width=1))
    fig.update_layout(barmode="group", bargap=0.3)
    fig.update_yaxes(title="Standardised (0 = average of 212 regions; + = more strain)")
    return finish(fig, f"Strain components: {r.system_code} index {r.strain:+.2f} ({r.strain_tier})",
                  f"Equal weights; rank {int(r.strain_rank)} of 212, rank band {int(r.rank_p05)}–{int(r.rank_p95)} across 2,000 weightings",
                  note="2024 values; vacancy from the 2024 staff survey. Bed shortage = fewer beds per 1,000 than average.", height=400, width=width)


def efficiency_scatter(country_eff: pd.DataFrame, highlight_country: str | None = None, width=None) -> go.Figure:
    """Q3 (revised after review): 32 countries, outcome without LOS vs spend, coloured by income group; robust frontier
    countries (on their income group's frontier in >= 80% of bootstrap resamples) marked."""
    c = country_eff.copy()
    hi = c[c.income_group == "High income"].sort_values("outcome_nolos")
    show = set(c[c.income_group != "High income"].country_name) | set(hi.country_name.head(3)) | set(hi.country_name.tail(3))
    if highlight_country:
        show.add(highlight_country)
    c["label"] = np.where(c.country_name.isin(show), c.country_name, "")
    fig = go.Figure()
    for inc, col, sym in [("High income", BLUE, "circle"), ("Upper middle income", ORANGE, "square"),
                          ("Lower middle income", "#00b894", "diamond"), ("Low income", CONTEXT_DARK, "triangle-up")]:
        d = c[c.income_group == inc]
        fig.add_trace(go.Scatter(x=d.spend, y=d.outcome_nolos, mode="markers+text", name=inc, text=d.label,
                                 textposition="top center", textfont=dict(size=10, color=INK2),
                                 marker=dict(color=col, size=10, symbol=sym, line=dict(color="#ffffff", width=1)),
                                 customdata=np.c_[d.frontier_membership_share * 100],
                                 hovertext=d.country_name, hovertemplate="%{hovertext}: USD %{x:,.0f}; outcome %{y:+.2f}; on frontier in %{customdata[0]:.0f}% of resamples<extra></extra>"))
    rob = c[c.frontier_membership_share >= 0.8]
    fig.add_trace(go.Scatter(x=rob.spend, y=rob.outcome_nolos, mode="markers", name="Robust frontier (≥80% of resamples)",
                             marker=dict(size=18, color="rgba(0,0,0,0)", line=dict(color=STATUS["good"], width=2)), hoverinfo="skip"))
    if highlight_country is not None and highlight_country in set(c.country_name):
        r = c.set_index("country_name").loc[highlight_country]
        fig.add_trace(go.Scatter(x=[r.spend], y=[r.outcome_nolos], mode="markers", name=highlight_country,
                                 marker=dict(size=22, color="rgba(0,0,0,0)", line=dict(color=STATUS["critical"], width=3)), hoverinfo="skip"))
    fig.update_xaxes(type="log", title="Health spend per person per year, USD (nominal, log scale), 2023–24")
    fig.update_yaxes(title="Outcome score: shorter waits, fewer readmissions (0 = average region)")
    return finish(fig, "Within each income group, spending more is only weakly associated with better waits and readmissions",
                  "32 countries (mean of their regions), 2023–24; length of stay excluded because it is structural (beds and model of care)",
                  note="Spend coefficient within income group +0.58 SD per log-USD (95% CI −0.04 to 1.20, p = 0.07; n = 32). Green rings: on their income "
                       "group's spend frontier in ≥80% of bootstrap resamples; the lowest spender in each group is on it by construction. Nominal USD, not PPP.",
                  height=560, width=width)


def recovery_distribution(board: pd.DataFrame, system_id: int | None = None, width=None) -> go.Figure:
    fig = go.Figure()
    for g, name, col in [("ed", "ED 4-hour", BLUE), ("waits", "Elective waits", ORANGE)]:
        v = (board[f"{g}_recovered_share"] * 100).clip(-50, 150)
        fig.add_trace(go.Histogram(x=v, name=name, marker_color=col, opacity=0.75, xbins=dict(start=-50, end=150, size=10)))
    fig.add_vline(x=100, line=dict(color=INK2, dash="dot"))
    fig.add_annotation(x=100, y=0.92, yref="paper", text="all lost ground<br>recovered", showarrow=False, xanchor="left", xshift=6, align="left", font=dict(color=INK2))
    if system_id is not None:
        r = board.set_index("system_id").loc[system_id]
        fig.add_vline(x=float(np.clip(r.ed_recovered_share * 100, -50, 150)), line=dict(color=BLUE, width=3))
        fig.add_vline(x=float(np.clip(r.waits_recovered_share * 100, -50, 150)), line=dict(color=ORANGE, width=3))
    fig.update_layout(barmode="overlay")
    fig.update_xaxes(title="Share of the pandemic deterioration recovered by 2024, % (clipped at −50 and 150)", ticksuffix="%")
    fig.update_yaxes(title="Regions")
    return finish(fig, "No region's throughput is back; ED has recovered about 40% of its lost ground",
                  "Per region: (worst phase − 2024) ÷ (worst phase − 2018–19 baseline); ED and elective waits",
                  note="Worst phase = the worse of the Acute and Recovery phase means." + (" Solid lines mark the selected region." if system_id is not None else ""),
                  height=420, width=width)
