from healthtrack.config import EXPECTED_ROWS
from healthtrack.data import load_all, performance_panel, workforce_panel
from healthtrack.forensics import run


def test_row_counts():
    t = load_all()
    for k, n in EXPECTED_ROWS.items():
        assert len(t[k]) == n


def test_joins_do_not_inflate_and_have_no_orphans():
    p, w = performance_panel(), workforce_panel()
    assert len(p) == 5936 and len(w) == 1484
    assert p[["country_name", "system_code", "year_quarter"]].notna().all().all()
    assert w[["country_name", "system_code"]].notna().all().all()


def test_natural_keys_and_country_consistency():
    r = run()
    assert r["keys"]["perf_natural_unique"] and r["keys"]["wf_natural_unique"]
    for f in ["performance", "workforce"]:
        assert r["joins"][f]["country_mismatch_vs_health_system"] == 0
        assert r["joins"][f]["orphan_system"] == 0
    assert r["joins"]["workforce"]["date_not_q4_of_survey_year"] == 0


def test_no_physically_impossible_values():
    r = run()
    assert all(v["impossible"] == 0 for v in r["ranges"].values())


def test_no_peer_outliers_beyond_borderline():
    from healthtrack.forensics_probes import run as probes
    r = probes()["peer_outliers_k5"]
    assert sum(v["n_flagged_on_noise_scale"] for v in r.values()) <= 5


def test_simulation_artefacts_hold():
    """Guards against reporting design artefacts as findings."""
    r = run()["structure"]
    q = r["pre_pandemic_quarter_means_icu"]
    assert max(q.values()) - min(q.values()) < 1.5  # no seasonality
    for m, d in r["area_type_means"].items():
        assert max(d.values()) - min(d.values()) <= 1.05  # no area_type gradient


def test_finish_enforces_footer_and_neutralises_dollar_latex():
    import plotly.graph_objects as go
    from healthtrack.charts import finish, has_footer
    f = finish(go.Figure(), "Spend $4,781 vs $5,537", "sub", note="cost $10")
    assert has_footer(f)
    assert "$" not in f.layout.title.text and "USD 4,781" in f.layout.title.text
