# Private Credit Covenant & Downside Stress Monitor

An automated Python & SQLite data pipeline built to ingest borrower financial statements, calculate leveraged lending credit metrics, track maintenance covenant headroom, and simulate floating-rate + EBITDA downside shocks.

## Why This Matters in Private Credit
Direct lending and lower-middle-market credit funds monitor borrower health quarterly against strict maintenance covenants. Because most private debt facilities carry **floating interest rates** (SOFR / EURIBOR + spread), credit analysts must continuously evaluate how margin compression or base-rate hikes impact **Debt Service Coverage (DSCR)** and **Net Leverage**.

## Pipeline Architecture
1. **Ingestion & Normalization (`src/ingest.py`):** Extracts Income Statement, Balance Sheet, and Cash Flow items via `yfinance` (with an offline deterministic fallback dataset), standardizes them into a relational SQLite database (`data/credit_portfolio.db`), and links borrower-specific maintenance covenant thresholds.
2. **Credit Analytics Engine (`src/credit_engine.py`):** Computes:
   - **Net Leverage:** `(Total Debt - Cash) / EBITDA`
   - **Interest Coverage (ICR):** `EBITDA / Cash Interest`
   - **Debt Service Coverage (DSCR):** `(EBITDA - CapEx - Cash Taxes) / (Cash Interest + Mandatory Amortization)`
   - **Covenant Classification:** Automatically flags borrowers as `COMPLIANT`, `WATCHLIST`, or `BREACH` based on headroom thresholds.
3. **Downside Stress Engine (`src/stress_test.py`):** Models a **-15% EBITDA haircut** alongside a **+200 bps floating-rate shock** to identify early covenant triggers.

## Quickstart
```bash
pip install -r requirements.txt
python main.py
```
Running `main.py` automatically creates the `data/` directory, populates `data/credit_portfolio.db`, prints the Base Case and Stress Case tables to the console, and exports CSV tear-sheets.

## Sample Output (Base Case vs. Downside Stress)

### Base Case: Borrower Covenant Monitor

| ticker   | borrower_name                         |   net_leverage |   max_leverage_cov |   icr |   dscr |   min_dscr_cov | covenant_status   |
|----------|---------------------------------------|----------------|--------------------|-------|--------|----------------|-------------------|
| GT       | Goodyear Tire & Rubber                |           4.46 |               4.50 |  3.56 |   0.84 |           1.15 | BREACH            |
| CLF      | Cleveland-Cliffs Inc.                 |           3.19 |               3.50 |  6.53 |   1.91 |           1.25 | COMPLIANT         |
| AUTO_LBO | Alpine Precision GmbH (Synthetic LBO) |           4.38 |               4.75 |  2.50 |   1.27 |           1.10 | WATCHLIST         |

### Downside Stress Test (-15% EBITDA | +200 bps Floating Rate)

| ticker   | borrower_name                         |   net_leverage |   max_leverage_cov |   icr |   dscr |   min_dscr_cov | covenant_status   |
|----------|---------------------------------------|----------------|--------------------|-------|--------|----------------|-------------------|
| GT       | Goodyear Tire & Rubber                |           5.25 |               4.50 |  2.22 |   0.47 |           1.15 | BREACH            |
| CLF      | Cleveland-Cliffs Inc.                 |           3.76 |               3.50 |  4.14 |   1.29 |           1.25 | BREACH            |
| AUTO_LBO | Alpine Precision GmbH (Synthetic LBO) |           5.15 |               4.75 |  1.72 |   0.98 |           1.10 | BREACH            |

## Planned Enhancements
- Add PDF tear-sheet export (`reportlab` / `matplotlib`) for Investment Committee packs
- Add multi-quarter historical trend tracking (LTM EBITDA bridge & leverage trajectory)
