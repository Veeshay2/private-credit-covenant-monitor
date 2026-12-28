import pytest

from src.ingest import get_fallback_data
from src.credit_engine import compute_credit_metrics


@pytest.mark.parametrize(
    "ticker, expected_leverage, expected_dscr, expected_status",
    [
        ("GT", 4.46, 0.83, "BREACH"),
        ("CLF", 2.81, 1.91, "COMPLIANT"),
        ("AUTO_LBO", 4.38, 1.27, "COMPLIANT"),
    ],
)
def test_credit_metrics(
    ticker,
    expected_leverage,
    expected_dscr,
    expected_status,
):
    results = compute_credit_metrics(get_fallback_data())

    borrower = results.loc[results["ticker"] == ticker].iloc[0]

    assert borrower["net_leverage"] == pytest.approx(expected_leverage)
    assert borrower["dscr"] == pytest.approx(expected_dscr)
    assert borrower["covenant_status"] == expected_status