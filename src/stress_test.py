import pandas as pd
from src.credit_engine import compute_credit_metrics


def run_downside_stress(
    df: pd.DataFrame,
    ebitda_haircut: float = 0.15,
    rate_shock_bps: float = 200.0
) -> pd.DataFrame:
    """
    Simulates a private credit downside case:
    - EBITDA drops by `ebitda_haircut` (e.g., -15%)
    - Floating-rate benchmark (SOFR/EURIBOR) rises by `rate_shock_bps` (+2.00%)
    """
    stressed = df.copy()
    rate_delta = rate_shock_bps / 10000.0

    stressed["ebitda"] = (stressed["ebitda"] * (1.0 - ebitda_haircut)).round(2)
    stressed["interest_expense"] = (
        stressed["interest_expense"] + (stressed["total_debt"] * rate_delta)
    ).round(2)

    return compute_credit_metrics(stressed)
