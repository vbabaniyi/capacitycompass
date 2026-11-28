import numpy as np
import pytest

from healthtrack.data import performance_panel, workforce_panel
from healthtrack.prep import build_panel, build_regions


@pytest.fixture(scope="module")
def panel():
    return build_panel()


def test_panel_shape_and_keys(panel):
    assert len(panel) == 5936
    assert not panel.duplicated(["system_id", "date_id"]).any()


def test_workforce_alignment(panel):
    wf = workforce_panel().set_index(["system_id", "survey_year"])
    row = panel[(panel.system_id == 1) & (panel.year == 2021)].iloc[0]
    assert row.wf_burnout_index == wf.loc[(1, 2021), "burnout_index"]
    assert row.wf_prev_burnout_index == wf.loc[(1, 2020), "burnout_index"]
    # previous-year survey missing only for 2018 (no 2017 survey)
    assert panel.loc[panel.year > 2018, "wf_prev_burnout_index"].notna().all()
    assert panel.loc[panel.year == 2018, "wf_prev_burnout_index"].isna().all()
    assert panel.wf_burnout_index.notna().all()


def test_performance_values_unchanged(panel):
    raw = performance_panel().sort_values(["system_id", "date_id"]).reset_index(drop=True)
    assert np.allclose(raw.elective_wait_weeks.values, panel.elective_wait_weeks.values)


def test_regions_table(panel):
    reg = build_regions(panel, workforce_panel())
    assert len(reg) == 212 and reg.system_id.is_unique
    sub = panel[(panel.system_id == 5) & panel.year.isin([2018, 2019])]
    assert reg.set_index("system_id").loc[5, "base_ed_4hr_pct"] == pytest.approx(sub.ed_4hr_pct.mean())
    assert reg.filter(like="base_").notna().all().all()
