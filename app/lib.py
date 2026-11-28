"""Cached data access for the app. Everything is precomputed by the pipeline; the app never retrains a model.
Every cached loader is keyed on the file's modification time, so regenerated artifacts are picked up without a
server restart (a long-running server otherwise keeps serving stale cached data)."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import plotly.io as pio
import streamlit as st

from healthtrack.config import ARTIFACTS, FIGURES, PROCESSED, ROOT


def _mtime(p: Path) -> float:
    return p.stat().st_mtime


@st.cache_data(show_spinner=False)
def _parquet(path: str, mtime: float) -> pd.DataFrame:
    return pd.read_parquet(path)


@st.cache_data(show_spinner=False)
def _json(path: str, mtime: float) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


@st.cache_data(show_spinner=False)
def _text(path: str, mtime: float) -> str:
    return Path(path).read_text(encoding="utf-8")


def _pq(name: str) -> pd.DataFrame:
    p = PROCESSED / name
    return _parquet(str(p), _mtime(p))


def board() -> pd.DataFrame:
    return _pq("region_board.parquet")


def panel() -> pd.DataFrame:
    return _pq("panel.parquet")


def country_efficiency() -> pd.DataFrame:
    return _pq("country_efficiency.parquet")


def artifact(name: str) -> dict:
    p = ARTIFACTS / name
    return _json(str(p), _mtime(p))


def report(name: str) -> str:
    p = ROOT / "reports" / name
    return _text(str(p), _mtime(p))


@st.cache_data(show_spinner=False)
def _impact_inputs(mtime: float) -> pd.DataFrame:
    from healthtrack.impact import region_inputs
    return region_inputs(panel())


def impact_inputs() -> pd.DataFrame:
    return _impact_inputs(_mtime(PROCESSED / "panel.parquet"))


def saved_figure(name: str):
    fig = pio.read_json(FIGURES / f"{name}.json")
    fig.update_layout(width=None, autosize=True)
    return fig


def region_label(b: pd.DataFrame, sid: int) -> str:
    r = b.set_index("system_id").loc[sid]
    return f"{r.system_code} · {r.country_name}"


def fmt_int(x) -> str:
    return f"{x:,.0f}"
