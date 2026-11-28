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


def test_combined_levers_add_up_and_no_double_count():
    e = estimate(_fixture(), "best_quartile", 0.8)
    assert np.allclose(e.bed_days_readm + e.bed_days_los, e.bed_days_total)
    obd = 3000 * 365 * 0.8
    naive = obd * e.readm_gap_pts / 100 + obd * (1 - np.minimum(e.los, e.los_bench) / e.los)
    assert (e.bed_days_total <= naive + 1e-6).all()   # combined <= sum of separate levers
    assert (e.bed_days_total >= 0).all()


def test_median_benchmark_is_country_mean():
    e = estimate(_fixture(), "median", 0.8)
    assert np.allclose(e.readm_bench[:4], 11.5) and np.allclose(e.los_bench[4:], 5.0)


def test_pooled_benchmark_uniform_country_gets_equal_gaps():
    e = estimate(_fixture(), "best_quartile", 0.8)
    b = e[e.country_id == 2]
    assert b.readm_gap_pts.nunique() == 1


def test_share_invariant_to_occupancy():
    a = estimate(_fixture(), "median", 0.7).share_of_occupied_bed_days
    b = estimate(_fixture(), "median", 0.9).share_of_occupied_bed_days
    assert np.allclose(a, b)


def test_environmental_cited_factors_and_hazardous_units():
    f = factors()
    c = f["carbon_kgco2e_per_bed_day"]
    assert c["low"]["value"] < c["central"]["value"] < c["high"]["value"]
    assert all("source" in c[k] for k in c)
    env = environmental(1000, f, "High income", 0.8)
    assert env["tco2e_central"] == pytest.approx(1000 * c["central"]["value"] / 1000)
    assert env["hazardous_waste_t_low"] == pytest.approx(1000 * 0.5 / 0.8 / 1000)  # per bed -> per occupied bed-day
    assert "cost_per_bed_day" in f
