"""Model tests. Synthetic fixtures are labelled as such and never used for findings."""
import numpy as np
import pandas as pd
import pytest

from healthtrack.models import StrainIndex, STRAIN_COMPONENTS, fdh_gap


def _fixture(n=40, seed=0):
    rng = np.random.default_rng(seed)  # SYNTHETIC TEST FIXTURE
    return pd.DataFrame({"icu_occupancy_pct": rng.uniform(60, 90, n), "ed_4hr_pct": rng.uniform(50, 90, n),
                         "elective_wait_weeks": rng.uniform(5, 30, n), "beds_per_1000": rng.uniform(1, 12, n),
                         "vacancy_rate_pct": rng.uniform(3, 20, n)})


def test_strain_components_standardised_and_directional():
    df = _fixture()
    m = StrainIndex().fit(df)
    z = m.components(df)
    assert np.allclose(z.mean(), 0, atol=1e-9) and np.allclose(z.std(), 1)
    worse = df.copy(); worse.loc[0, "ed_4hr_pct"] -= 10; worse.loc[0, "beds_per_1000"] /= 2
    assert m.score(worse).iloc[0] > m.score(df).iloc[0]  # lower ED and fewer beds raise strain


def test_strain_weights_normalised():
    df = _fixture(); m = StrainIndex().fit(df)
    a = m.score(df, {k: 1 for k in STRAIN_COMPONENTS}); b = m.score(df)
    assert np.allclose(a, b)


def test_fdh_gap():
    inp = np.array([1.0, 2.0, 3.0, 4.0]); out = np.array([0.5, 0.2, 0.9, 0.1])
    g = fdh_gap(inp, out)
    assert g.tolist() == pytest.approx([0.0, 0.3, 0.0, 0.8])


def test_saved_model_outputs_exist_and_cover_all_regions():
    from healthtrack.config import ARTIFACTS, PROCESSED
    s = pd.read_parquet(PROCESSED / "region_scores.parquet")
    assert len(s) == 212 and s.system_id.is_unique
    assert s.throughput_class.isin(["Recovered", "Partial", "Not recovered"]).all()
    for f in ["strain_index.json", "recovery_classifier.json", "efficiency_frontier.json"]:
        assert (ARTIFACTS / "models" / f).exists()
