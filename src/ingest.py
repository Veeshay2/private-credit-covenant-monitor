import os
import sqlite3
import pandas as pd
import yfinance as yf

DB_PATH = "data/credit_portfolio.db"

# Sample leveraged/industrial tickers to simulate a private credit borrower book
BORROWERS = {
    "GT": {"name": "Goodyear Tire & Rubber", "max_leverage": 4.5, "min_dscr": 1.15, "amort_rate": 0.05},
    "CLF": {"name": "Cleveland-Cliffs Inc.", "max_leverage": 3.5, "min_dscr": 1.25, "amort_rate": 0.05},
    "TEN": {"name": "Tenneco / Auto Industrial", "max_leverage": 4.25, "min_dscr": 1.10, "amort_rate": 0.05},
}


def init_db(db_path: str = DB_PATH) -> sqlite3.Connection:
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS borrower_financials (
            ticker TEXT,
            borrower_name TEXT,
            period TEXT,
            revenue REAL,
            ebitda REAL,
            capex REAL,
            cash_taxes REAL,
            interest_expense REAL,
            total_debt REAL,
            cash REAL,
            max_leverage_cov REAL,
            min_dscr_cov REAL,
            amort_rate REAL,
            PRIMARY KEY (ticker, period)
        )
    """)
    return conn


def get_fallback_data() -> pd.DataFrame:
    """Deterministic fallback dataset (in USD millions) if offline or API rate-limited."""
    rows = [
        ("GT", "Goodyear Tire & Rubber", "2025-Q4", 5100.0, 480.0, 220.0, 45.0, 135.0, 2450.0, 310.0, 4.50, 1.15, 0.05),
        ("CLF", "Cleveland-Cliffs Inc.", "2025-Q4", 4950.0, 620.0, 180.0, 70.0, 95.0, 1980.0, 240.0, 3.50, 1.25, 0.05),
        ("AUTO_LBO", "Alpine Precision GmbH (Synthetic LBO)", "2025-Q4", 820.0, 145.0, 32.0, 18.0, 58.0, 680.0, 45.0, 4.75, 1.10, 0.025),
    ]
    cols = [
        "ticker", "borrower_name", "period", "revenue", "ebitda", "capex",
        "cash_taxes", "interest_expense", "total_debt", "cash",
        "max_leverage_cov", "min_dscr_cov", "amort_rate"
    ]
    return pd.DataFrame(rows, columns=cols)


def fetch_yfinance_snapshot(ticker: str, meta: dict) -> dict | None:
    """Pulls latest annual/TTM figures from yfinance and normalizes to USD millions."""
    try:
        t = yf.Ticker(ticker)
        inc = t.financials
        bs = t.balance_sheet
        cf = t.cashflow

        if inc.empty or bs.empty or cf.empty:
            return None

        col = inc.columns[0]
        period = col.strftime("%Y-%m-%d")

        def safe_get(df: pd.DataFrame, keys: list[str], default: float = 0.0) -> float:
            for k in keys:
                if k in df.index and pd.notna(df.loc[k, col]):
                    return abs(float(df.loc[k, col])) / 1e6
            return default

        revenue = safe_get(inc, ["Total Revenue"])
        ebitda = safe_get(inc, ["EBITDA", "Normalized EBITDA"])
        interest = safe_get(inc, ["Interest Expense", "Interest Expense Non Operating"])
        taxes = safe_get(inc, ["Tax Provision"])
        capex = safe_get(cf, ["Capital Expenditure"])
        total_debt = safe_get(bs, ["Total Debt"])
        cash = safe_get(bs, ["Cash And Cash Equivalents", "Cash Cash Equivalents And Short Term Investments"])

        if ebitda == 0 or total_debt == 0:
            return None

        return {
            "ticker": ticker,
            "borrower_name": meta["name"],
            "period": period,
            "revenue": round(revenue, 2),
            "ebitda": round(ebitda, 2),
            "capex": round(capex, 2),
            "cash_taxes": round(taxes, 2),
            "interest_expense": round(interest, 2),
            "total_debt": round(total_debt, 2),
            "cash": round(cash, 2),
            "max_leverage_cov": meta["max_leverage"],
            "min_dscr_cov": meta["min_dscr"],
            "amort_rate": meta["amort_rate"],
        }
    except Exception:
        return None



def run_ingestion(offline: bool = True) -> pd.DataFrame:
    conn = init_db()

    try:
        if offline:
            df = get_fallback_data()
        else:
            records = []

            for ticker, meta in BORROWERS.items():
                snap = fetch_yfinance_snapshot(ticker, meta)

                if snap is not None:
                    records.append(snap)

            df = (
                pd.DataFrame(records)
                if records
                else get_fallback_data()
            )

        df.to_sql(
            "borrower_financials",
            conn,
            if_exists="replace",
            index=False
        )

        return df

    finally:
        conn.close()

