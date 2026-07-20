"""
Step 5: Sensitivity analysis.

Goal: show how much the DCF's implied share price swings based on the
two assumptions that matter most -- discount rate (WACC) and terminal
growth rate. This is the standard way analysts communicate that a DCF
is a range of outcomes, not one "right" number, and it's exactly why
step 4's valuation shouldn't be read as gospel.
"""

import numpy as np
import pandas as pd
import yfinance as yf

from step2_clean_data import TICKER
from step3_forecast import build_forecast
from step4_dcf_valuation import run_dcf

WACC_RANGE = np.arange(0.07, 0.115, 0.01)              # 7% to 11%
TERMINAL_GROWTH_RANGE = np.arange(0.015, 0.04, 0.005)  # 1.5% to 3.5%


def build_sensitivity_table(ticker, forecast=None, info=None):
    # Fetch the forecast and company info ONCE, then reuse them across
    # every combination below -- otherwise this would hit the yfinance
    # API 25 times for data that never changes. Callers that already have
    # this data (like the dashboard) can pass it in directly.
    if forecast is None:
        forecast, _assumptions = build_forecast(ticker)
    if info is None:
        info = yf.Ticker(ticker).info

    rows = {}
    for wacc in WACC_RANGE:
        row = {}
        for tg in TERMINAL_GROWTH_RANGE:
            result = run_dcf(
                ticker,
                discount_rate=wacc,
                terminal_growth_rate=tg,
                forecast=forecast,
                info=info,
            )
            row[f"{tg * 100:.1f}%"] = round(result["implied_share_price"], 2)
        rows[f"{wacc * 100:.1f}%"] = row

    table = pd.DataFrame(rows).T
    table.index.name = "WACC \\ Terminal Growth"

    return table, info.get("currentPrice")


def main():
    table, current_price = build_sensitivity_table(TICKER)

    print(f"\n=== {TICKER}: Implied Share Price Sensitivity ===")
    print("(rows = WACC, columns = terminal growth rate)\n")
    print(table.to_string())

    print(f"\nCurrent market price: ${current_price:,.2f}")

    output_path = f"data/{TICKER}_sensitivity.csv"
    table.to_csv(output_path)
    print(f"Saved to {output_path}")


if __name__ == "__main__":
    main()
