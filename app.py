"""
Automated DCF Evaluator -- Streamlit dashboard.

Ties steps 1-5 together into an interactive tool: enter any public
company's ticker, adjust the WACC and terminal growth assumptions, and
see the valuation update live -- including a sensitivity table showing
how much those assumptions actually matter.

Run with:  streamlit run app.py
"""

import os
import sys

import streamlit as st
import yfinance as yf

# Make the src/ modules importable when running `streamlit run app.py`
# from the project root.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))

from step2_clean_data import get_clean_financials  # noqa: E402
from step3_forecast import build_forecast  # noqa: E402
from step4_dcf_valuation import run_dcf  # noqa: E402
from step5_sensitivity import build_sensitivity_table  # noqa: E402

st.set_page_config(page_title="Automated DCF Evaluator", layout="wide")


@st.cache_data(ttl=3600, show_spinner=False)
def load_company_data(ticker):
    """
    Fetch everything that depends on the TICKER but not on the WACC/
    terminal growth sliders. Cached so dragging a slider recomputes the
    (fast, local) DCF math without re-hitting the yfinance API.
    """
    historical = get_clean_financials(ticker)
    forecast, historical_assumptions = build_forecast(ticker)
    info = yf.Ticker(ticker).info
    return historical, forecast, historical_assumptions, info


st.title("Automated DCF Evaluator")
st.caption(
    "Pulls a company's live financials, builds a 5-year forecast from historical "
    "trends, and discounts the projected cash flows to an implied share price."
)

st.sidebar.header("Assumptions")
ticker_input = st.sidebar.text_input("Ticker", value="AAPL").strip().upper()
wacc = st.sidebar.slider(
    "Discount rate (WACC)", min_value=0.05, max_value=0.15, value=0.09, step=0.005,
    format="%.3f",
)
terminal_growth = st.sidebar.slider(
    "Terminal growth rate", min_value=0.01, max_value=0.04, value=0.025, step=0.0025,
    format="%.4f",
)
st.sidebar.caption(
    "These two assumptions drive most of the valuation swing -- see the "
    "sensitivity table below for how much."
)

if not ticker_input:
    st.info("Enter a ticker in the sidebar to get started.")
    st.stop()

try:
    with st.spinner(f"Pulling {ticker_input}'s financials..."):
        historical, forecast, historical_assumptions, info = load_company_data(ticker_input)
except Exception as exc:
    st.error(
        f"Couldn't pull data for '{ticker_input}'. Double-check the ticker "
        f"(e.g. AAPL, MSFT, GOOGL) and try again.\n\nDetails: {exc}"
    )
    st.stop()

company_name = info.get("longName", ticker_input)
result = run_dcf(
    ticker_input,
    discount_rate=wacc,
    terminal_growth_rate=terminal_growth,
    forecast=forecast,
    info=info,
)

st.subheader(f"{company_name} ({ticker_input})")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Implied Share Price", f"${result['implied_share_price']:,.2f}")
col2.metric("Current Market Price", f"${result['current_price']:,.2f}")
upside = (result["implied_share_price"] / result["current_price"] - 1) * 100
col3.metric("Implied Upside / Downside", f"{upside:+.1f}%")
col4.metric("Enterprise Value", f"${result['enterprise_value'] / 1e9:,.1f}B")

verdict = "UNDERVALUED" if upside > 0 else "OVERVALUED"
st.caption(f"At these assumptions, the model implies {ticker_input} is **{verdict}**.")

st.divider()

left, right = st.columns(2)
with left:
    st.markdown("**Historical financials**")
    st.dataframe(historical, use_container_width=True)
with right:
    st.markdown("**5-year forecast**")
    st.dataframe(forecast, use_container_width=True)

st.markdown("**Forecasted Free Cash Flow ($)**")
st.bar_chart(forecast["Free Cash Flow"])

st.divider()

st.markdown("**Sensitivity: Implied Share Price by WACC and Terminal Growth**")
with st.spinner("Building sensitivity grid..."):
    sensitivity_table, current_price = build_sensitivity_table(
        ticker_input, forecast=forecast, info=info
    )
try:
    st.dataframe(
        sensitivity_table.style.background_gradient(cmap="RdYlGn", axis=None),
        use_container_width=True,
    )
except ImportError:
    # background_gradient needs matplotlib; fall back gracefully if it's missing
    st.dataframe(sensitivity_table, use_container_width=True)

st.caption(
    "Rows = WACC, columns = terminal growth rate. Compare every cell against "
    f"the current market price of ${current_price:,.2f}."
)
