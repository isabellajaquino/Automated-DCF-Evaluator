# Automated DCF Evaluator

A Python tool that pulls a public company's financials and builds a discounted cash flow (DCF) valuation.

## Project stages

1. **Pull data** (`src/step1_pull_data.py`) — pull one company's key financials using `yfinance` and print them. ✅
2. **Clean and structure the data** (`src/step2_clean_data.py`) — turn raw statements into a clean historical table (revenue, EBITDA, FCF, margins, growth). ✅
3. **Project forward** (`src/step3_forecast.py`) — forecast revenue/EBITDA/FCF 5 years out using historical average growth rate and margins. *You are here.*
4. **Discount cash flows** — apply WACC to get enterprise value and implied share price
5. **Polish** — sensitivity tables, charts, maybe a Streamlit dashboard

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
python src/step1_pull_data.py
python src/step2_clean_data.py
python src/step3_forecast.py
```

## Log

- 2026-07-20: Project started. Step 1 script pulls AAPL's income statement and key stats via yfinance.
- 2026-07-20: Step 2 added — cleans raw statements into a historical Revenue/EBITDA/FCF table with margins and growth rates, saved to `data/AAPL_historical_summary.csv`.
- 2026-07-20: Step 3 added — projects Revenue/EBITDA/FCF 5 years forward using historical average growth rate and margins, saved to `data/AAPL_forecast.csv`.
