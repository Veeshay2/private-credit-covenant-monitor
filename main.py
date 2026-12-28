from tabulate import tabulate
from src.ingest import run_ingestion
from src.credit_engine import compute_credit_metrics
from src.stress_test import run_downside_stress

DISPLAY_COLS = [
    "ticker", "borrower_name", "net_leverage", "max_leverage_cov",
    "icr", "dscr", "min_dscr_cov", "covenant_status"
]


def main() -> None:
    raw_df = run_ingestion(offline=True)
    base_df = compute_credit_metrics(raw_df)
    print(base_df[[
    "ticker",
    "ebitda",
    "total_debt",
    "cash",
    "cfads",
    "total_debt_service",
    "net_leverage",
    "dscr",
    "covenant_status"
]].to_string(index=False))
    stress_df = run_downside_stress(raw_df, ebitda_haircut=0.15, rate_shock_bps=200.0)

    print("\n=== BASE CASE: BORROWER COVENANT MONITOR ===")
    print(tabulate(base_df[DISPLAY_COLS], headers="keys", tablefmt="github", showindex=False))

    print("\n=== DOWNSIDE STRESS TEST (-15% EBITDA | +200 bps Floating Rate) ===")
    print(tabulate(stress_df[DISPLAY_COLS], headers="keys", tablefmt="github", showindex=False))

    base_df.to_csv("data/base_case_report.csv", index=False)
    stress_df.to_csv("data/stress_case_report.csv", index=False)
    print("\nSaved CSV tear-sheets to data/base_case_report.csv and data/stress_case_report.csv")


if __name__ == "__main__":
    main()
