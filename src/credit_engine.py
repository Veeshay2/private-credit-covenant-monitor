import pandas as pd


def compute_credit_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """Calculates core private credit metrics and evaluates maintenance covenants."""
    out = df.copy()

    out["net_debt"] = (out["total_debt"] - out["cash"]).clip(lower=0)
    out["net_leverage"] = (out["net_debt"] / out["ebitda"]).round(2)
    out["icr"] = (out["ebitda"] / out["interest_expense"]).round(2)

    # Cash Flow Available for Debt Service (CFADS) & Debt Service Coverage Ratio (DSCR)
    out["cfads"] = out["ebitda"] - out["capex"] - out["cash_taxes"]
    out["mandatory_amort"] = out["total_debt"] * out["amort_rate"]
    out["total_debt_service"] = out["interest_expense"] + out["mandatory_amort"]
    out["dscr"] = (out["cfads"] / out["total_debt_service"]).round(2)

    # Headroom calculations
    out["leverage_headroom_x"] = (out["max_leverage_cov"] - out["net_leverage"]).round(2)
    out["dscr_headroom_x"] = (out["dscr"] - out["min_dscr_cov"]).round(2)

    def classify_status(row: pd.Series) -> str:
        if row["net_leverage"] > row["max_leverage_cov"] or row["dscr"] < row["min_dscr_cov"]:
            return "BREACH"
        if row["leverage_headroom_x"] <= 0.35 or row["dscr_headroom_x"] <= 0.15:
            return "WATCHLIST"
        return "COMPLIANT"

    out["covenant_status"] = out.apply(classify_status, axis=1)
    return out
