"""Shared chart system. Every figure goes through `finish()`, which stamps the mandatory synthetic-data footer
(brief RULE) plus the measurement note, so no chart can ship without it. Palette validated with the dataviz
validator: categorical slots 1-3 pass all-pairs CVD checks; contrast relief is provided by direct labels + tables."""
from __future__ import annotations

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
           width: int = 900) -> go.Figure:
    """title = the finding (headline), subtitle = what/where/when measured, note = method/caveat line."""
    foot = FOOTER + (f"<br>{note}" if note else "")
    n_lines = foot.count("<br>") + 1
    bottom = 70 + 16 * n_lines
    fig.update_layout(
        title=dict(text=f"<b>{title}</b>" + (f"<br><span style='font-size:13px;color:{INK2}'>{subtitle}</span>" if subtitle else ""),
                   x=0.01, xanchor="left", y=0.97, yanchor="top", font=dict(size=17, color=INK)),
        font=dict(family=FONT, size=12, color=INK),
        paper_bgcolor="#ffffff", plot_bgcolor="#ffffff",
        margin=dict(l=70, r=30, t=95 if subtitle else 70, b=bottom),
        height=height, width=width,
        legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="right", x=1, font=dict(color=INK2)),
        hoverlabel=dict(bgcolor="#ffffff", font=dict(family=FONT, color=INK)),
    )
    fig.update_xaxes(showgrid=False, linecolor=AXIS, tickfont=dict(color=INK2), title_font=dict(color=INK2), zeroline=False)
    fig.update_yaxes(gridcolor=GRID, linecolor=AXIS, tickfont=dict(color=INK2), title_font=dict(color=INK2), zeroline=False)
    fig.add_annotation(text=f"<span style='font-size:10.5px;color:{INK2}'>{foot}</span>", xref="paper", yref="paper",
                       x=0, y=0, yshift=-(bottom - 12), xanchor="left", yanchor="bottom", showarrow=False, align="left")
    fig._ht_footer = True  # marker checked by tests
    return fig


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
