"""Shared chart system. Every figure goes through `finish()`, which stamps the mandatory synthetic-data footer
(brief RULE) plus the measurement note, so no chart can ship without it. Palette validated with the dataviz
validator: categorical slots 1-3 pass all-pairs CVD checks; contrast relief is provided by direct labels + tables."""
from __future__ import annotations

import re
import textwrap

import plotly.graph_objects as go

from .config import FIGURES, FOOTER

BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"   # categorical slots 1-3 (fixed order)
SERIES = [BLUE, ORANGE, AQUA]
CONTEXT = "#c2c2c2"        # recessive context lines (not an identity colour)
CONTEXT_DARK = "#8a8a8a"
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
STATUS = {"good": "#0aac23", "warning": "#fbb315", "serious": "#f18a59", "critical": "#dc3c3d"}
DIVERGING = ["#1757ac", "#519ced", "#efefef", "#f18a59", "#dc3c3d"]  # blue <-> red, grey midpoint
SEQUENTIAL = ["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"]
FONT = "system-ui, -apple-system, Segoe UI, sans-serif"


def finish(fig: go.Figure, title: str, subtitle: str = "", note: str = "", height: int = 480,
           width: int | None = 900, right: int = 30) -> go.Figure:
    """title = the finding (headline), subtitle = what/where/when measured, note = method/caveat line.
    width=None lets the figure fill its container (Streamlit app); notes then wrap for a ~760 px column."""
    # Plotly renders text between two "$" as LaTeX, which silently destroys titles: write currency as "USD".
    title, subtitle, note = (re.sub(r"\$\s?(?=[0-9])", "USD ", t).replace("$", "USD ") for t in (title, subtitle, note))
    chars = max(60, int((width or 760) / 6.4))  # ~10.5px font: wrap so the note never runs off the canvas
    wrapped = "<br>".join(textwrap.wrap(note, chars)) if note else ""
    foot = FOOTER + (f"<br>{wrapped}" if wrapped else "")
    n_lines = foot.count("<br>") + 1
    bottom = 70 + 16 * n_lines
    fig.update_layout(
        title=dict(text=f"<b>{title}</b>" + (f"<br><span style='font-size:13px;color:{INK2}'>{subtitle}</span>" if subtitle else ""),
                   x=0.01, xanchor="left", y=0.97, yanchor="top", font=dict(size=17, color=INK)),
        font=dict(family=FONT, size=12, color=INK),
        paper_bgcolor="#ffffff", plot_bgcolor="#ffffff",
        margin=dict(l=70, r=right, t=105 if subtitle else 75, b=bottom),
        height=height, width=width, autosize=width is None,
        legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="right", x=1, font=dict(color=INK2)),
        hoverlabel=dict(bgcolor="#ffffff", font=dict(family=FONT, color=INK)),
    )
    fig.update_xaxes(showgrid=False, linecolor=AXIS, tickfont=dict(color=INK2), title_font=dict(color=INK2), zeroline=False)
    fig.update_yaxes(gridcolor=GRID, linecolor=AXIS, tickfont=dict(color=INK2), title_font=dict(color=INK2), zeroline=False)
    fig.add_annotation(text=f"<span style='font-size:10.5px;color:{INK2}'>{foot}</span>", xref="paper", yref="paper",
                       x=0, y=0, yshift=-(bottom - 12), xanchor="left", yanchor="bottom", showarrow=False, align="left")
    fig._ht_footer = True  # marker checked by tests
    return fig


PHASE_BANDS = [(10, 15, "Acute pandemic"), (16, 20, "Recovery")]  # date_id: 1 = 2018 Q1; Acute 2020 Q2-2021 Q3, Recovery 2021 Q4-2022 Q4


def repel(values, min_gap):
    """Spread end-of-line label positions so no two are closer than min_gap (keeps order; data marks unchanged)."""
    order = sorted(range(len(values)), key=lambda i: values[i])
    pos = [values[i] for i in order]
    for i in range(1, len(pos)):
        pos[i] = max(pos[i], pos[i - 1] + min_gap)
    shift = (sum(values[i] for i in order) - sum(pos)) / len(pos)  # re-centre around the data
    out = [0.0] * len(values)
    for i, o in enumerate(order):
        out[o] = pos[i] + shift
    return out


def quarter_axis(fig: go.Figure, first: int = 1, last: int = 28, title: str = "") -> None:
    """Numeric quarter axis (date_id) with one labelled tick per year at Q1, so phase bands align to quarter edges."""
    ticks = [d for d in range(first, last + 1) if (d - 1) % 4 == 0]
    fig.update_xaxes(tickvals=ticks, ticktext=[str(2018 + (d - 1) // 4) for d in ticks],
                     range=[first - 0.6, last + 0.6], title=title or None)


def phase_bands(fig: go.Figure, label_y: float = 1.0) -> None:
    for a, b, lab in PHASE_BANDS:
        fig.add_vrect(x0=a - 0.5, x1=b + 0.5, fillcolor="#f2f2f2", opacity=0.8, line_width=0, layer="below")
        fig.add_annotation(x=(a + b) / 2, y=label_y, yref="paper", text=lab, showarrow=False, yanchor="top",
                           font=dict(color=INK2, size=11))  # inside the plot area, clear of the legend


def has_footer(fig: go.Figure) -> bool:
    return any(FOOTER in (a.text or "") for a in fig.layout.annotations)


def save(fig: go.Figure, name: str, scale: float = 2.0) -> str:
    if not has_footer(fig):
        raise ValueError(f"figure {name} has no synthetic-data footer")
    FIGURES.mkdir(parents=True, exist_ok=True)
    path = FIGURES / f"{name}.png"
    fig.write_image(path, scale=scale)
    fig.write_json(FIGURES / f"{name}.json")
    return str(path.relative_to(FIGURES.parents[1])).replace("\\", "/")
