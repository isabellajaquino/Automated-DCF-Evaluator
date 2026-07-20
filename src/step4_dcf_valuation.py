"""
Step 4: Discount the forecasted cash flows to a valuation.

Goal: take the 5-year FCF forecast from step 3, discount it back to
today's dollars using a discount rate (WACC), add a terminal value for
everything beyond year 5, and back out an implied share price to compare
against the current market price.
"""

import yfinance as yf

from step2_clean_data import TICKER
from step3_forecast import build_forecast

# Assumptions -- these are the two biggest levers in any DCF, and small
# changes here swing the valuation a lot (that sensitivity is exactly
# what step 5's sensitivity table will illustrate). A more advanced
# version could derive WACC from CAPM; here we use a reasonable fixed
# assumption to keep the model transparent.
DISCOUNT_RATE = 0.09           # WACC
TERMINAL_GROWTH_RATE = 0.025   # perpetuity growth rate, ~long-run GDP growth


def present_value_of_forecast(forecast, discount_rate):
    """Discount each forecasted year's FCF back to today and sum them."""
    pv_total = 0
    for i, (_year, row) in enumerate(forecast.iterrows(), start=1):
        pv_total += row["Free Cash Flow"] / (1 + discount_rate) ** i
    return pv_total


def present_value_of_terminal_value(last_fcf, discount_rate, terminal_growth_rate, years_out):
    """
    Everything after year 5 is estimated as a growing perpetuity, then
    discounted back to today just like any other future cash flow.
    """
    terminal_value = last_fcf * (1 + terminal_growth_rate) / (discount_rate - terminal_growth_rate)
    return terminal_value / (1 + discount_rate) ** years_out


def run_dcf(
    ticker,
    discount_rate=DISCOUNT_RATE,
    terminal_growth_rate=TERMINAL_GROWTH_RATE,
    forecast=None,
    info=None,
):
    """
    forecast and info can be passed in to skip re-fetching from yfinance --
    useful for step 5, which runs this dozens of times over a grid of
    assumptions and would otherwise hit the network on every call.
    """
    if forecast is None:
        forecast, _assumptions = build_forecast(ticker)
    if info is None:
        info = yf.Ticker(ticker).info

    pv_fcf = present_value_of_forecast(forecast, discount_rate)
    last_fcf = forecast["Free Cash Flow"].iloc[-1]
    pv_terminal = present_value_of_terminal_value(
        last_fcf, discount_rate, terminal_growth_rate, len(forecast)
    )

    enterprise_value = pv_fcf + pv_terminal

    total_debt = info.get("totalDebt") or 0
    total_cash = info.get("totalCash") or 0
    shares_outstanding = info.get("sharesOutstanding")
    current_price = info.get("currentPrice")

    net_debt = total_debt - total_cash
    equity_value = enterprise_value - net_debt
    implied_share_price = equity_value / shares_outstanding

    return {
        "pv_fcf": pv_fcf,
        "pv_terminal": pv_terminal,
        "enterprise_value": enterprise_value,
        "net_debt": net_debt,
        "equity_value": equity_value,
        "shares_outstanding": shares_outstanding,
        "implied_share_price": implied_share_price,
        "current_price": current_price,
    }


def main():
    result = run_dcf(TICKER)

    print(f"\n=== {TICKER}: DCF Valuation ===\n")
    print(f"Discount rate (WACC):        {DISCOUNT_RATE * 100:.1f}%")
    print(f"Terminal growth rate:        {TERMINAL_GROWTH_RATE * 100:.1f}%\n")
    print(f"PV of 5-year forecasted FCF: ${result['pv_fcf']:,.0f}")
    print(f"PV of terminal value:        ${result['pv_terminal']:,.0f}")
    print(f"Enterprise Value:            ${result['enterprise_value']:,.0f}")
    print(f"Less: Net Debt:              ${result['net_debt']:,.0f}")
    print(f"Equity Value:                ${result['equity_value']:,.0f}\n")
    print(f"Shares outstanding:          {result['shares_outstanding']:,}")
    print(f"Implied share price:         ${result['implied_share_price']:,.2f}")
    print(f"Current market price:        ${result['current_price']:,.2f}")

    upside = (result["implied_share_price"] / result["current_price"] - 1) * 100
    verdict = "UNDERVALUED" if upside > 0 else "OVERVALUED"
    print(f"\nImplied upside/downside:     {upside:+.1f}% -> model suggests stock is {verdict}")


if __name__ == "__main__":
    main()
