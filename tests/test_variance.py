"""The nested variance-components estimator recovers known components (SYNTHETIC simulation, same design as the data:
32 countries with 4/8/12 regions, 4 quarters). Backs flagship claim H3."""
import numpy as np
import pandas as pd

from healthtrack.strategy_checks import _nested_components


def test_estimator_unbiased_on_simulated_panels():
    rng = np.random.default_rng(7)
    est = []
    for _ in range(120):
        rows = []
        for c in range(32):
            uc = rng.normal(0, 2)
            for r in range([4, 8, 12][c % 3]):
                ur = rng.normal(0, 1)
                for q in range(4):
                    rows.append((c, c * 100 + r, uc + ur + rng.normal(0, 0.5)))
        est.append(_nested_components(pd.DataFrame(rows, columns=["country_id", "system_id", "v"]), "v"))
    m = np.mean(est, axis=0)
    assert abs(m[0] - 4) < 0.35 and abs(m[1] - 1) < 0.05 and abs(m[2] - 0.25) < 0.01
