import pandas as pd

from src.ingest import get_fallback_data
from src.credit_engine import compute_credit_metrics
from src.stress_test import run_downside_stress


def test_downside_stress():

    raw = get_fallback_data()
    base = compute_credit_metrics(raw)

    stressed = run_downside_stress(
        raw,
        ebitda_haircut=0.15,
        rate_shock_bps=200.0,
    )

    assert (stressed["net_leverage"] > base["net_leverage"]).all()
    assert (stressed["dscr"] < base["dscr"]).all()
    assert (stressed["covenant_status"] == "BREACH").all()


def test_stress_does_not_modify_original_data():

    raw = get_fallback_data()
    original = raw.copy(deep=True)

    run_downside_stress(raw)

    pd.testing.assert_frame_equal(raw, original)