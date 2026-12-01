# Test results (task A5)

- **Date:** 2026-11-28
- **Code tested:** branch `anahi/A2-screens`, commit `412f888` (main with C2 strategy, plus the A2 screens)
- **Command:** `pytest -v --cov=src`, then `pytest -m <category>` for each category
- **Result:** 183 tests, **183 passed, 0 failed**
- **Code coverage of `src/`:** **99%** (383 statements, 4 not run, all in `data_loader.py`)

## 1. Automated tests by category

Every test has exactly one marker from `pytest.ini` (D21), and pytest runs with `--strict-markers`.

| Category    | What it checks                                                                      | Passed  |
| ----------- | ----------------------------------------------------------------------------------- | ------- |
| Unit        | One function on its own (returns, weights, dollars, input checks, strategy rules)   | 92      |
| Integration | Two or more modules together (data loading into analysis, strategy into comparison) | 8       |
| Acceptance  | One acceptance criterion end to end through the app (AppTest)                       | 1       |
| Negative    | Bad input or bad data gives a clear error, not a wrong answer                       | 75      |
| Regression  | Results on our saved data that must not change, and fixed bugs                      | 7       |
| **Total**   |                                                                                     | **183** |

Coverage by module:

| Module           | Coverage |
| ---------------- | -------- |
| `analysis.py`    | 100%     |
| `comparison.py`  | 100%     |
| `data_loader.py` | 96%      |
| `models.py`      | 100%     |
| `strategy.py`    | 100%     |
| `validation.py`  | 100%     |

`app.py` is tested with Streamlit's `AppTest` (`tests/test_app.py`) and by the manual run below, not by the coverage number.

## 2. Acceptance criteria (manual run in the app)

Steps: `streamlit run app.py` on the commit above, then the actions below. The criteria are in `docs/acceptance-criteria.md`.

| AC  | Steps followed                                                      | Expected                                                                                                    | Actual                                                                                                                                          | Result                          | Evidence                                                                                       |
| --- | ------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------- | ---------------------------------------------------------------------------------------------- |
| AC1 | Typed `10000`, chose each profile, clicked **Suggest my portfolio** | 4 different stocks, at least 3 sectors, weights total 100.00%, dollars total $10,000.00                     | Conservative: PFE, JNJ, AAPL, CVX. Balanced: JNJ, COP, MRK, AAPL. Growth: COP, MRK, EOG, AAPL. Each has 3 sectors; total "100.00% · $10,000.00" | Pass                            | `04-growth-suggestion.png`; `test_real_data_passes_every_hard_rule`                            |
| AC2 | Same run; read the stock table and the two explanations             | 15 stocks with ticker, company, sector, return; 4 marked ✓; both explanations shown; 3 different portfolios | As expected; the 3 profiles give 3 different portfolios                                                                                         | Pass                            | `04-growth-suggestion.png`; `test_real_data_gives_3_different_portfolios`                      |
| AC3 | Scrolled down after the Growth run                                  | Equal-weight row with return and value; loss $1,000.00, remaining $9,000.00                                 | Equal weight 43.62%, $14,361.56; difference $359.54; loss $1,000.00, remaining $9,000.00                                                        | Pass                            | `05-comparison-drop.png`                                                                       |
| AC4 | Clicked with a blank amount; then with `abc` and no profile         | The exact messages and no portfolio                                                                         | "Please enter an investment amount."; then both the number and the profile messages; no tables                                                  | Pass                            | `02-error-blank.png`, `03-error-abc.png`; `test_app.py`, `test_validation.py` (all 7 messages) |
| AC5 | Ran the data tests; opened the app                                  | Bad prices count as missing; 15 stocks, 3 sectors, 252 days load                                            | As expected; the app footer shows 2025-11-18 to 2026-11-18, 15 stocks                                                                           | Pass                            | `test_bad_price_counts_as_missing`, `test_real_data_files_load`                                |
| AC6 | Hand check in a spreadsheet (task A6)                               | Every value within $0.01 or 0.01%                                                                           | See `docs/calculation-verification.md`                                                                                                          | Pending (A6)                    |                                                                                                |
| AC7 | Ran Growth twice; ran the order test                                | The same 4 stocks, weights, and dollars both times                                                          | The same both times                                                                                                                             | Pass                            | `test_same_input_gives_the_same_portfolio_in_any_order`                                        |
| AC8 | Fresh clone on a second computer, following the README              | Tests pass; app opens with the notice; no AI library                                                        | The notice shows on the start page (`01-start.png`); `requirements.txt` has no AI library. Fresh clone not run yet                              | Pending (Mon 11/30 final check) | `01-start.png`                                                                                 |

App results for $10,000 (used by the A6 hand check):

| Profile      | Stocks and weights                  | Portfolio return | Final value | Equal-weight return | Equal-weight value |
| ------------ | ----------------------------------- | ---------------- | ----------- | ------------------- | ------------------ |
| Conservative | PFE 30%, JNJ 25%, AAPL 25%, CVX 20% | 30.99%           | $13,098.99  | 32.05%              | $13,205.33         |
| Balanced     | JNJ 35%, COP 25%, MRK 20%, AAPL 20% | 43.21%           | $14,320.68  | 43.23%              | $14,323.06         |
| Growth       | COP 40%, MRK 30%, EOG 20%, AAPL 10% | 47.21%           | $14,721.10  | 43.62%              | $14,361.56         |

## 3. Bugs found and fixed

| Bug                                                                                                                    | How we found it                                               | Fix                                           | Test that now guards it                                                                  |
| ---------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------- | --------------------------------------------- | ---------------------------------------------------------------------------------------- |
| The app's footer used `start_data` instead of `start_date`, so the bottom of the page crashed after a valid suggestion | Code review; then a new check that the app shows no exception | Corrected the field name                      | `test_valid_input_shows_four_stocks_and_every_section` (`assert len(at.exception) == 0`) |
| The stock table showed the sector in the Company column and had no Sector column (§4B)                                 | Code review of the stock table                                | Company = company name; added a Sector column | Manual check, `04-growth-suggestion.png`                                                 |
| Percents had a leading space (" 12.34%")                                                                               | Code review against the CONTRACT.md format                    | Format `:.2f`                                 | Manual check                                                                             |
| Typos in on-screen text                                                                                                | Code review                                                   | Corrected                                     | Manual check                                                                             |
| Test file errors while writing the tests (a missing comma, "palces", "excepton", wrong indentation)                    | pytest failed or collected 0 tests                            | Corrected                                     | pytest: 181 passed                                                                       |
