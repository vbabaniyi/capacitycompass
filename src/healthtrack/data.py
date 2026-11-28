"""Load and join the star schema. Raw files are read only, never written."""
from __future__ import annotations

from functools import lru_cache

import pandas as pd

from .config import EXPECTED_ROWS, RAW, RAW_FILES

BOOL_COLS = {"country": ["is_oecd_member", "is_eu_member"], "date": ["is_acute_pandemic"]}


def load_raw(name: str) -> pd.DataFrame:
    df = pd.read_csv(RAW / RAW_FILES[name], encoding="utf-8-sig")
    for c in BOOL_COLS.get(name, []):
        df[c] = df[c].map({"TRUE": True, "FALSE": False, True: True, False: False}).astype(bool)
    if name == "date":
        df["quarter_start_date"] = pd.to_datetime(df["quarter_start_date"])
        df["quarter_end_date"] = pd.to_datetime(df["quarter_end_date"])
    return df


@lru_cache(maxsize=1)
def load_all() -> dict[str, pd.DataFrame]:
    tables = {k: load_raw(k) for k in RAW_FILES}
    for k, n in EXPECTED_ROWS.items():
        if len(tables[k]) != n:
            raise ValueError(f"{k}: expected {n} rows, got {len(tables[k])}")
    return tables


def _dims(t):
    country = t["country"]
    system = t["health_system"].drop(columns=["country_id"])  # country comes from the fact row (brief rule)
    return country, system


def performance_panel() -> pd.DataFrame:
    """Region x quarter panel with country, region and date attributes. 5,936 rows, one per system_id x date_id."""
    t = load_all()
    country, system = _dims(t)
    df = (t["performance"]
          .merge(system, on="system_id", how="left", validate="many_to_one")
          .merge(country, on="country_id", how="left", validate="many_to_one")
          .merge(t["date"], on="date_id", how="left", validate="many_to_one"))
    if len(df) != EXPECTED_ROWS["performance"]:
        raise ValueError("join inflated performance rows")
    return df


def workforce_panel() -> pd.DataFrame:
    """Region x survey-year panel (survey fieldwork in Q4). 1,484 rows."""
    t = load_all()
    country, system = _dims(t)
    df = (t["workforce"]
          .merge(system, on="system_id", how="left", validate="many_to_one")
          .merge(country, on="country_id", how="left", validate="many_to_one")
          .merge(t["date"][["date_id", "year", "quarter", "year_quarter", "pandemic_phase"]],
                 on="date_id", how="left", validate="many_to_one"))
    if len(df) != EXPECTED_ROWS["workforce"]:
        raise ValueError("join inflated workforce rows")
    return df
