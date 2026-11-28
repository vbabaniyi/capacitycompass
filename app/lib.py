"""Cached data access for the app. Everything is precomputed by the pipeline; the app never retrains a model."""
from __future__ import annotations

import json

import pandas as pd
import plotly.io as pio
import streamlit as st

from healthtrack.config import ARTIFACTS, FIGURES, PROCESSED, ROOT


@st.cache_data(show_spinner=False)
def board() -> pd.DataFrame:
    return pd.read_parquet(PROCESSED / "region_board.parquet")


@st.cache_data(show_spinner=False)
def panel() -> pd.DataFrame:
    return pd.read_parquet(PROCESSED / "panel.parquet")


@st.cache_data(show_spinner=False)
def country_efficiency() -> pd.DataFrame:
    return pd.read_parquet(PROCESSED / "country_efficiency.parquet")


@st.cache_data(show_spinner=False)
def artifact(name: str) -> dict:
    return json.loads((ARTIFACTS / name).read_text(encoding="utf-8"))


@st.cache_data(show_spinner=False)
def report(name: str) -> str:
    return (ROOT / "reports" / name).read_text(encoding="utf-8")


@st.cache_data(show_spinner=False)
def impact_inputs() -> pd.DataFrame:
    from healthtrack.impact import region_inputs
    return region_inputs(panel())


def saved_figure(name: str):
    fig = pio.read_json(FIGURES / f"{name}.json")
    fig.update_layout(width=None, autosize=True)
    return fig


def region_label(b: pd.DataFrame, sid: int) -> str:
    r = b.set_index("system_id").loc[sid]
    return f"{r.system_code} · {r.country_name}"


def fmt_int(x) -> str:
    return f"{x:,.0f}"
