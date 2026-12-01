# Stock Portfolio Suggestion Engine

> **Educational only.** This app is not financial advice. It makes no trades, and past
> returns do not guarantee future results.

## Description

A small web app for beginners that suggests a 4-stock portfolio from an amount of money
and a risk profile (Conservative, Balanced, or Growth). It uses one year of saved
historical prices for 15 stocks in 3 sectors, explains why it chose each stock, compares
the suggestion with an equal split, and shows what happens if every chosen stock falls 10%.
It is our final project for CMPE 165 (Software Engineering Process Management) at
San Jose State University, Fall 2026. The strategy is our own rules in code: the app
never calls an AI.

## Team

| Name | Role |
|---|---|
| Hyunjae Lee | Lead, data, and calculations (`data_loader.py`, `analysis.py`) |
| Anahi Carrasco | Screens, input checks, and testing (`app.py`, `validation.py`) |
| Chelsea Pham | Strategy, scenario, and architecture (`strategy.py`, `comparison.py`) |

## Features

- **Input:** type an amount ($1.00 to $10,000,000) and pick a risk profile. A blank,
  negative, or non-numeric amount shows a clear message, and nothing else runs.
- **Stock analysis:** a table of all 15 stocks with the ticker, company, sector, and
  historical return for the past year. The 4 chosen stocks are marked.
- **Portfolio suggestion:** 4 different stocks from at least 3 sectors, with the percent
  and the dollars for each stock. The dollars add up to your amount to the cent.
  - **Conservative** picks the calmest stocks (lowest volatility).
  - **Balanced** picks the best return per unit of risk (return / volatility).
  - **Growth** picks the highest past returns.
- **Explanations:** "Why these stocks" and "How your risk profile changed this", with the
  numbers that decided each choice.
- **Portfolio return and estimated value** after one year, based on the past year.
- **Equal-weight comparison:** the same 4 stocks at 25% each, and the difference in dollars.
- **-10% scenario:** the estimated loss and the remaining value if all 4 stocks fall 10%.

## Setup

You need **Python 3.12 or newer** and **Git**.

**macOS**

```bash
git clone https://github.com/jaeswdev/CS-165-Final.git
cd CS-165-Final
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

**Windows (PowerShell)**

```powershell
git clone https://github.com/jaeswdev/CS-165-Final.git
cd CS-165-Final
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

The app opens in your browser at http://localhost:8501.

**Run the tests** (with the virtual environment active):

```bash
pytest                 # all tests
pytest -m negative     # one category: unit, integration, acceptance, negative, or regression
pytest --cov=src       # test coverage
```

## Dependencies

From `requirements.txt`:

| Package | Version | Used for |
|---|---|---|
| streamlit | 1.67.0 | the web app screens |
| pandas | 3.1.1 | reading and cleaning the price data |
| numpy | 2.5.5 | the number handling in the data cleaning |
| pytest | 9.2.0 | the tests |
| pytest-cov | 7.1.0 | the test coverage report |
| openpyxl | 3.1.5 | the calculation check spreadsheet |
| yfinance | 1.8.0 | downloading the data again (only in `scripts/download_data.py`; the app never uses it) |

## Data source

- **Source:** Yahoo Finance, through the [yfinance](https://github.com/ranaroussi/yfinance) library.
- **Stocks (15, in 3 sectors):**
  Technology: AAPL, MSFT, NVDA, ORCL, CSCO.
  Healthcare: JNJ, UNH, PFE, MRK, ABBV.
  Energy: XOM, CVX, COP, SLB, EOG.
- **Period:** November 18, 2025 to November 18, 2026 (252 trading days), **adjusted close**
  prices (adjusted for splits and dividends).
- **Sector labels:** from yfinance `Ticker.info["sector"]`, recorded in the `sector_source`
  column of `data/stocks.csv`.
- **Saved data:** the prices were downloaded once and saved in `data/prices.csv` and
  `data/stocks.csv`, so the app works offline and gives the same numbers every time.
  Bad prices (blank, text, zero, or negative) are cleaned when the data is loaded.
  The full details are in [data/README.md](data/README.md).
- **Download again:** `python scripts/download_data.py`

## Documents

- **Report:** [docs/report.docx](docs/report.docx)
- **Slides:** [docs/slides.pdf](docs/slides.pdf)
- **Loom video (1 minute):** [add the Loom link here] (https://www.loom.com/share/22b00d1345b949bc8651bd63741ffda6)
- **Architecture and design:** [docs/architecture.md](docs/architecture.md)
- **Requirements and acceptance criteria:** [docs/acceptance-criteria.md](docs/acceptance-criteria.md)
- **Test results:** [docs/test-results.md](docs/test-results.md)
- **Calculation check:** [docs/calculation-verification.md](docs/calculation-verification.md)
- **Screenshots:** [docs/screenshots/](docs/screenshots/)

## AI use

We used Claude to help write code, tests, and documents, and we checked and tested
everything ourselves. The app itself never calls an AI. Every use is logged in
[docs/ai-log.md](docs/ai-log.md), and the summary is in
[docs/ai-use-disclosure.md](docs/ai-use-disclosure.md).
