"""
Step 3: Project revenue, EBITDA, and Free Cash Flow forward.

Goal: use the historical growth rate and margins from step 2 to build a
5-year forward forecast. This forecasted Free Cash Flow is the core input
step 4 will discount back to a present value.
"""

import pandas as pd

from step2_clean_data import TICKER, get_clean_financials

FORECAST_YEARS = 5


def build_forecast(ticker):
    historical = get_clean_financials(ticker)

    # Simplifying assumption: project forward using the AVERAGE historical
    # growth rate and margins. A real analyst would adjust these based on
    # company-specific outlook (new products, competition, macro), not
    # just extrapolate the past -- but this is a reasonable, defensible
    # starting point for a first model.
    avg_revenue_growth = historical["Revenue Growth %"].mean() / 100
    avg_ebitda_margin = historical["EBITDA Margin %"].mean() / 100
    avg_fcf_margin = historical["FCF Margin %"].mean() / 100

    last_year = int(historical.index.max())
    last_revenue = historical.loc[last_year, "Revenue"]

    years = [last_year + i for i in range(1, FORECAST_YEARS + 1)]
    revenues = []
    revenue = last_revenue
    for _ in years:
        revenue = revenue * (1 + avg_revenue_growth)
        revenues.append(revenue)

    forecast = pd.DataFrame(index=years)
    forecast.index.name = "Year"
    forecast["Revenue"] = revenues
    forecast["EBITDA"] = forecast["Revenue"] * avg_ebitda_margin
    forecast["Free Cash Flow"] = forecast["Revenue"] * avg_fcf_margin

    assumptions = {
        "avg_revenue_growth_%": round(avg_revenue_growth * 100, 2),
        "avg_ebitda_margin_%": round(avg_ebitda_margin * 100, 2),
        "avg_fcf_margin_%": round(avg_fcf_margin * 100, 2),
    }

    return forecast.round(2), assumptions


def main():
    forecast, assumptions = build_forecast(TICKER)

    print(f"\n=== {TICKER}: Forecast Assumptions (based on historical averages) ===")
    for key, value in assumptions.items():
        print(f"{key}: {value}%")

    print(f"\n=== {TICKER}: {FORECAST_YEARS}-Year Forecast ===\n")
    print(forecast.to_string())

    output_path = f"data/{TICKER}_forecast.csv"
    forecast.to_csv(output_path)
    print(f"\nSaved to {output_path}")


if __name__ == "__main__":
    main()
