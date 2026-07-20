"""
Step 2: Clean and structure the pulled data.

Goal: turn the raw multi-year statements from step 1 into a tidy table
with just what the DCF needs: Revenue, EBITDA, and Free Cash Flow per
year, plus margins/growth rates that step 3 will use to build forecasts.
"""

import os

import pandas as pd
import yfinance as yf

TICKER = "AAPL"


def get_clean_financials(ticker):
    company = yf.Ticker(ticker)

    income_stmt = company.financials
    cash_flow = company.cashflow

    revenue = income_stmt.loc["Total Revenue"]

    # EBITDA — use it directly if yfinance provides it, else derive it
    # from operating income + depreciation & amortization
    if "EBITDA" in income_stmt.index:
        ebitda = income_stmt.loc["EBITDA"]
    else:
        operating_income = income_stmt.loc["Operating Income"]
        d_and_a = cash_flow.loc["Depreciation And Amortization"]
        ebitda = operating_income + d_and_a

    # Free Cash Flow — use it directly if available, else derive it
    # as operating cash flow minus capital expenditures
    if "Free Cash Flow" in cash_flow.index:
        fcf = cash_flow.loc["Free Cash Flow"]
    else:
        operating_cash_flow = cash_flow.loc["Operating Cash Flow"]
        capex = cash_flow.loc["Capital Expenditure"]  # already negative
        fcf = operating_cash_flow + capex

    summary = pd.DataFrame(
        {
            "Revenue": revenue,
            "EBITDA": ebitda,
            "Free Cash Flow": fcf,
        }
    )

    # Columns come back as dates (most recent year first) — sort oldest
    # to newest so growth rates read left-to-right the way you'd expect
    summary = summary.sort_index()
    summary.index = summary.index.year
    summary.index.name = "Year"

    # The income statement and cash flow statement don't always cover the
    # same years (cash flow sometimes includes one extra older year) —
    # drop any year missing Revenue since it's the anchor for everything else
    summary = summary.dropna(subset=["Revenue"])

    # Derived metrics step 3 will use to build the forward forecast
    summary["Revenue Growth %"] = summary["Revenue"].pct_change() * 100
    summary["EBITDA Margin %"] = summary["EBITDA"] / summary["Revenue"] * 100
    summary["FCF Margin %"] = summary["Free Cash Flow"] / summary["Revenue"] * 100

    return summary.round(2)


def main():
    summary = get_clean_financials(TICKER)

    print(f"\n=== {TICKER}: Historical Revenue, EBITDA, FCF ===\n")
    print(summary.to_string())

    os.makedirs("data", exist_ok=True)
    output_path = f"data/{TICKER}_historical_summary.csv"
    summary.to_csv(output_path)
    print(f"\nSaved to {output_path}")


if __name__ == "__main__":
    main()
