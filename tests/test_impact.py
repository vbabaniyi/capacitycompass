import numpy as np
import pandas as pd
import pytest

from healthtrack.impact import environmental, estimate, factors


def _fixture():  # SYNTHETIC TEST FIXTURE: two countries, four regions each
    return pd.DataFrame({"system_code": [f"X{i}" for i in range(8)], "country_id": [1] * 4 + [2] * 4,
                         "country_name": ["A"] * 4 + ["B"] * 4, "income_group": ["High income"] * 8,
                         "pop_k": [1000.0] * 8, "beds_per_1000": [3.0] * 8,
                         "readm": [10, 11, 12, 13, 9, 9, 9, 9.0], "los": [6, 6, 7, 8, 5, 5, 5, 5.0],
                         "beds": [3000.0] * 8})


def test_readmission_bed_days_identity_and_los_cancels():
    e = estimate(_fixture(), "median", 0.8)
    obd = 3000 * 365 * 0.8
    assert np.allclose(e.bed_days_readm, obd * e.readm_gap_pts / 100)
    assert (e.bed_days_total >= 0).all()


def test_no_gap_for_uniform_country_and_benchmark_region():
    e = estimate(_fixture(), "best_quartile", 0.8)
    assert (e[e.country_id == 2].bed_days_total == 0).all()
    assert e.iloc[0].readm_gap_pts == 0  # best region in country A


def test_share_invariant_to_occupancy():
    a = estimate(_fixture(), "median", 0.7).share_of_occupied_bed_days
    b = estimate(_fixture(), "median", 0.9).share_of_occupied_bed_days
    assert np.allclose(a, b)


def test_environmental_uses_cited_factors_in_order():
    f = factors()
    c = f["carbon_kgco2e_per_bed_day"]
    assert c["low"]["value"] < c["central"]["value"] < c["high"]["value"]
    assert all("source" in c[k] for k in c)
    env = environmental(1000, f)
    assert env["tco2e_central"] == pytest.approx(1000 * c["central"]["value"] / 1000)
