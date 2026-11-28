import pandas as pd
import pytest

from healthtrack.advice import recommendations
from healthtrack.config import PROCESSED


@pytest.fixture(scope="module")
def board():
    return pd.read_parquet(PROCESSED / "region_board.parquet")


def test_every_region_gets_advice_without_error(board):
    for r in board.to_dict("records"):
        recs = recommendations(r)
        assert recs and all({"kind", "headline", "evidence", "caveat"} <= set(x) for x in recs)
        assert recs[-1]["kind"] == "Monitor"


def test_no_causal_language(board):
    banned = [" causes ", " will reduce", " will improve", "guarantee"]
    for r in board.head(40).to_dict("records"):
        text = " ".join(x["headline"] + " " + x["evidence"] + " " + x["caveat"] for x in recommendations(r)).lower()
        assert not any(b in text for b in banned)


def test_readmission_rule_fires_only_with_real_gap(board):
    for r in board.to_dict("records"):
        kinds = [x["headline"] for x in recommendations(r)]
        has = any("readmission target" in k for k in kinds)
        assert has == (bool(r["readm_owned"]) and r["readm_gap_pts"] >= 0.5)


def test_advice_and_impact_agree_on_owned_gaps(board):
    """The app must never say 'no owned gap' for a region the impact estimate credits with an owned gap."""
    for r in board.to_dict("records"):
        kinds = {x["kind"] for x in recommendations(r)}
        if r["owned_bed_days"] > 0 and (r["readm_gap_pts"] >= 0.5 or r["los_gap_days"] >= 0.2):
            assert "Maintain" not in kinds, r["system_code"]


def test_no_every_weighting_claim(board):
    for r in board.to_dict("records"):
        assert all("every one of" not in x["evidence"] for x in recommendations(r))
