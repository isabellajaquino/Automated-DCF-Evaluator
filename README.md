# Automated DCF Evaluator

A Python tool that pulls a public company's financials and builds a discounted cash flow (DCF) valuation.

## Project stages

1. **Pull data** (`src/step1_pull_data.py`) — pull one company's key financials using `yfinance` and print them. ✅
2. **Clean and structure the data** (`src/step2_clean_data.py`) — turn raw statements into a clean historical table (revenue, EBITDA, FCF, margins, growth). ✅
3. **Project forward** (`src/step3_forecast.py`) — forecast revenue/EBITDA/FCF 5 years out using historical average growth rate and margins. ✅
4. **Discount cash flows** (`src/step4_dcf_valuation.py`) — discount forecasted FCF + terminal value at WACC to get enterprise value, equity value, and implied share price. ✅
5. **Sensitivity analysis** (`src/step5_sensitivity.py`) — grid of implied share prices across a range of WACC and terminal growth assumptions. ✅
6. **Interactive dashboard** (`app.py`) — Streamlit app: enter any ticker, adjust WACC/terminal growth with sliders, see the valuation and sensitivity table update live. *You are here.*

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Run individual steps

```bash
python src/step1_pull_data.py
python src/step2_clean_data.py
python src/step3_forecast.py
python src/step4_dcf_valuation.py
python src/step5_sensitivity.py
```

## Run the dashboard

```bash
streamlit run app.py
```

This opens the app in your browser. Enter any public company's ticker in the sidebar and adjust the assumption sliders to see the valuation update in real time.

## Log

- 2026-07-20: Project started. Step 1 script pulls AAPL's income statement and key stats via yfinance.
- 2026-07-20: Step 2 added — cleans raw statements into a historical Revenue/EBITDA/FCF table with margins and growth rates, saved to `data/AAPL_historical_summary.csv`.
- 2026-07-20: Step 3 added — projects Revenue/EBITDA/FCF 5 years forward using historical average growth rate and margins, saved to `data/AAPL_forecast.csv`.
- 2026-07-20: Step 4 added — discounts forecasted FCF and a terminal value back to present value using a 9% WACC and 2.5% terminal growth rate, then backs out enterprise value, equity value, and implied share price vs. current market price. Model currently implies AAPL is significantly overvalued vs. market price — a good illustration of how sensitive DCFs are to assumptions.
- 2026-07-20: Step 5 added — sensitivity table showing implied share price across a 5x5 grid of WACC (7-11%) and terminal growth (1.5-3.5%) assumptions, saved to `data/AAPL_sensitivity.csv`.
- 2026-07-20: Step 6 added — `app.py`, a Streamlit dashboard wiring steps 1-5 together interactively. Company data is cached so slider changes recompute instantly without re-hitting the yfinance API.
