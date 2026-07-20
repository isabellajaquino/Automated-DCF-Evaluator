"""
Step 1: Pull one company's financial data.

Goal: prove we can get real financial data into Python before building
anything on top of it. Change TICKER below to any public company.
"""

import yfinance as yf

TICKER = "AAPL"


def main():
    company = yf.Ticker(TICKER)

    info = company.info
    print(f"\n=== {info.get('longName', TICKER)} ({TICKER}) ===")
    print(f"Sector: {info.get('sector')}")
    print(f"Current price: {info.get('currentPrice')}")
    print(f"Market cap: {info.get('marketCap'):,}")
    print(f"Shares outstanding: {info.get('sharesOutstanding'):,}")

    print("\n--- Income Statement (last 4 years, annual) ---")
    income_stmt = company.financials
    print(income_stmt)

    print("\n--- Cash Flow Statement (last 4 years, annual) ---")
    cash_flow = company.cashflow
    print(cash_flow)


if __name__ == "__main__":
    main()
