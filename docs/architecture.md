# Architecture and design

Stock Portfolio Suggestion Engine, CMPE 165 final project (task C5, owner: Chelsea).
This page explains how the app is built and why. It follows CONTRACT.md and the code
in `app.py` and `src/`. The two pictures are also saved as PNG files in `docs/diagrams/`
for the slides.

## 1. The layers

We use a **layered architecture** (here, the code is split into layers, and each
layer only calls the layer below it). There are 6 modules in 3 layers.

```mermaid
flowchart TB
    user(["User in a web browser"])

    subgraph P["Presentation layer"]
        app["app.py<br/>Streamlit screens + controller"]
    end

    subgraph L["Logic layer (pure functions)"]
        val["validation.py<br/>validator"]
        strat["strategy.py<br/>strategy engine"]
        calc["analysis.py<br/>calculator"]
        comp["comparison.py<br/>scenario engine"]
    end

    subgraph D["Data layer"]
        loader["data_loader.py<br/>data service"]
        csvp["CsvProvider<br/>(used by the app)"]
        yfp["YahooFinanceProvider<br/>(used by the download script)"]
    end

    files[("data/prices.csv<br/>data/stocks.csv")]
    script["scripts/download_data.py"]
    yahoo(["Yahoo Finance (yfinance)<br/>outside the app"])

    user --> app
    app --> val
    app --> strat
    app --> calc
    app --> comp
    strat --> calc
    comp --> calc
    calc --> loader
    loader --> csvp
    csvp --> files
    script -.->|run once to download| yfp
    yfp -.-> yahoo
    script -.->|saves| files
```

Rules that keep the layers clean (CONTRACT.md):

- Calls go **down only**. A lower layer never calls a higher one.
- Only `app.py` imports Streamlit. Only `analysis.py` calls `data_loader.py`.
- Logic functions are **pure**: no file reads, no printing, no network
  (the one exception is `analysis.load_stock_stats`).
- The app reads only the saved files in `data/`. It never downloads data and never calls an AI.

## 2. Why layered

We chose a layered architecture for 3 reasons from our project:

1. **Three people built it at the same time.** Each layer has a clear job, and
   CONTRACT.md fixes the function names between the layers. So Henry, Anahi, and
   Chelsea each built and tested their own modules before the others were finished.
2. **Easy to test.** The logic layer has no screens and no files, so `pytest` can
   check every rule with small made-up numbers, and the whole test suite runs in a few seconds.
3. **Easy to change one part.** The screens, the math, and the data source each
   live in one place. A new data source or a new strategy changes one layer only
   (see section 7).

**A style we rejected: MVC (Model-View-Controller).** In MVC the view and the model
talk to each other and update each other. Streamlit already redraws the whole page
on every click, so a separate view and controller would only add code. Our app is a
simple "ask, compute, show" flow, so layers fit better. (Pipe and filter was also
too narrow: our steps are not one straight line, because the app calls 4 different
logic modules.)

## 3. The 6 modules

| Module | Layer | Responsibility (one sentence) | Owner | Main functions |
|---|---|---|---|---|
| `app.py` | Presentation | Shows the screens and, as the controller, calls the logic modules in order. | Anahi | the Streamlit page |
| `validation.py` | Logic | Checks the amount and the risk profile before any other work runs. | Anahi | `parse_amount`, `validate_profile` |
| `analysis.py` | Logic | Does all the math: returns, volatility, portfolio return, final value, and dollars per stock. | Henry | `load_stock_stats`, `portfolio_return`, `final_value`, `allocate_dollars` |
| `strategy.py` | Logic | Picks 4 stocks and their weights for each risk profile, explains why, and checks the hard rules. | Chelsea | `suggest_portfolio`, `check_rules`, `register_strategy` |
| `comparison.py` | Logic | Compares our portfolio with equal weights and shows what happens if every stock falls. | Chelsea | `compare_equal_weight`, `decline_scenario` |
| `data_loader.py` | Data | Reads, cleans, and checks the saved price data. | Henry | `load_dataset`, `CsvProvider`, `YahooFinanceProvider` |

Shared data classes (`StockStats`, `Holding`, `Portfolio`, `Comparison`, `Scenario`)
live in `src/models.py`. They are frozen (they cannot be changed after they are
made), so one module cannot change another module's result by mistake.

## 4. Sequence: "Suggest my portfolio"

This shows one request, from the button click to the result, and **where each
error is caught**.

```mermaid
sequenceDiagram
    actor U as User
    participant A as app.py
    participant V as validation.py
    participant C as analysis.py
    participant D as data_loader.py
    participant S as strategy.py
    participant X as comparison.py

    U->>A: amount + risk profile, click the button
    A->>V: parse_amount(text), validate_profile(profile)
    alt bad input (blank, "-50", "abc", no profile)
        V-->>A: (None, message)
        A-->>U: show the message and stop (no other module runs)
    end
    V-->>A: (amount, None), (profile, None)

    A->>C: load_stock_stats() (cached)
    C->>D: load_dataset()
    alt missing file or bad data
        D-->>C: raise DataError
        C-->>A: DataError
        A-->>U: show a clear data error and stop
    end
    D-->>C: Dataset (cleaned prices + stocks)
    C-->>A: list of StockStats (15 stocks)

    A->>S: suggest_portfolio(profile, stats, amount)
    S->>S: select(): rank, pick 4, set weights
    S->>C: allocate_dollars, portfolio_return, final_value
    C-->>S: dollars, return, final value
    S->>S: explain(), then check_rules() as the last check
    alt a hard rule is broken
        S-->>A: raise ValueError
        A-->>U: show an error instead of a wrong portfolio
    end
    S-->>A: Portfolio

    A->>X: compare_equal_weight(portfolio), decline_scenario(portfolio, 0.10)
    X->>C: portfolio_return, final_value
    X-->>A: Comparison, Scenario
    A-->>U: tables, "Why these stocks", comparison, -10% scenario
```

Where errors are caught, in order:

1. **Bad input** stops in `validation.py`, before any data or math runs. The app shows
   the exact message from CONTRACT.md.
2. **Bad data** (a missing file, too few days, fewer than 3 sectors) raises `DataError`
   in the data layer. The app shows a clear message instead of a crash. Bad prices
   (blank, text, zero, or negative) are cleaned before this, as missing values (D18).
3. **A broken rule** is caught by `check_rules`, the last step of `suggest_portfolio`.
   A wrong portfolio is never shown.

## 5. Internal APIs

| Module | Function | Inputs | Output | Errors |
|---|---|---|---|---|
| validation | `parse_amount` | `text: str \| None` | `(amount, None)` or `(None, message)` | none: bad input returns a message |
| validation | `validate_profile` | `value: str \| None` | `(profile, None)` or `(None, message)` | none: bad input returns a message |
| data_loader | `load_dataset` | `data_dir` (default `data/`) | `Dataset` (prices, stocks) | `DataError` |
| data_loader | `PriceProvider.load` | none | `Dataset` | `DataError` |
| analysis | `load_stock_stats` | `data_dir` (default `data/`) | `list[StockStats]`, sorted by ticker | `DataError` |
| analysis | `historical_return` | `start_price`, `end_price` | fraction, e.g. 0.1234 | `ValueError` if start price is 0 or less |
| analysis | `portfolio_return` | `weights`, `returns` (dicts by ticker) | fraction | `ValueError` if weights don't add up to 1 or a return is missing |
| analysis | `final_value` | `amount`, `port_return` | dollars, rounded to cents | none |
| analysis | `allocate_dollars` | `weights`, `amount` | dollars by ticker, exact to the cent | `ValueError` if weights don't add up to 1 |
| strategy | `suggest_portfolio` | `profile`, `stats`, `amount` | `Portfolio` (4 holdings + texts) | `ValueError` for an unknown profile or a broken rule |
| strategy | `check_rules` | `portfolio` | list of broken rules (empty = all pass) | none |
| strategy | `register_strategy` | `name`, `strategy` | none (adds a profile) | `TypeError`, `ValueError` |
| comparison | `compare_equal_weight` | `portfolio` | `Comparison` | `ValueError` from `portfolio_return` |
| comparison | `decline_scenario` | `portfolio`, `drop` (default 0.10) | `Scenario` (loss, remaining value) | `ValueError` if drop is not between 0 and 1 |

## 6. Design patterns

### Strategy pattern (used in `strategy.py`)

**What it is:** each risk profile is one class with the same two methods,
`select()` (pick 4 stocks and weights) and `explain()` (write the two texts).
They all follow one interface, `ProfileStrategy`. `STRATEGIES` maps each profile
name to its object, so `suggest_portfolio` simply does `STRATEGIES[profile]`
with no chain of `if profile == ...`.

| Profile | Ranks the stocks by | Weights by rank |
|---|---|---|
| Conservative | lowest volatility (calmest first) | 30% / 25% / 25% / 20% |
| Balanced | historical return ÷ volatility | 35% / 25% / 20% / 20% |
| Growth | highest historical return | 40% / 30% / 20% / 10% |

All three share one picking rule: take the best-ranked stock from 3 different
sectors, then the next best stock left. A tie goes to the ticker first A-Z (D7, D8).

- **Benefits:** a new profile is one new class plus one `register_strategy()` call
  (D20), and its name added to `validation.PROFILES`, with no change to the app, the
  math, or the other profiles. Each profile is small and can be tested on its own.
- **Trade-offs:** more classes than one long function, and a reader has to look in
  a few places to see all the rules. We keep the shared steps in helper functions
  (`pick_four`, `weights_by_rank`) so each class stays short.
- **Why we chose it:** the instructions ask for our own strategy and our own meaning
  of each risk profile, and the professor asked on Nov 24 for strategies that plug in
  without changing other code. The Strategy pattern does exactly that (D13).

### PriceProvider interface (used in `data_loader.py`)

`PriceProvider` is the same idea for data sources (D19). `CsvProvider` reads the
saved files (the app uses only this one). `YahooFinanceProvider` downloads from
Yahoo Finance (only the download script uses it). Both send their tables through
the same `clean_dataset` function, so the cleaning rules are the same everywhere.

## 7. What changes if...

| Change | Files that change | Files that stay untouched |
|---|---|---|
| **A new strategy** (for example "Dividend") | `strategy.py`: one new class and one `register_strategy()` call; `validation.py`: add the new name to `PROFILES` (the app's select box shows the profiles from this tuple); `tests/test_strategy.py`: tests for it | `app.py`, `analysis.py`, `comparison.py`, `data_loader.py`, the data files |
| **A new data provider** (for example a CSV from another site, or an API) | `data_loader.py`: one new `PriceProvider` class that returns the same `Dataset`; its tests | `app.py`, `validation.py`, `analysis.py`, `strategy.py`, `comparison.py` |
| **100 stocks instead of 15** | `scripts/download_data.py` (the ticker list), the data files, `data/README.md`, and `MAX_TICKERS` in `data_loader.py` (the instructions allow at most 20, so this is a requirement change); `CONTRACT.md` | `strategy.py` (it ranks any number of stocks and sectors), `analysis.py`, `comparison.py`, `validation.py`. In `app.py` the 100-row stock table may need paging. |

If a provider later **corrects an old price**, we download again with
`scripts/download_data.py` and replace only the rows that changed (see `data/README.md`).
The app keeps working from the saved files the whole time.
