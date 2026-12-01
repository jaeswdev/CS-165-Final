# AI-use disclosure

**Summary.** All three of us (Hyunjae Lee, Anahi Carrasco, and Chelsea Pham) used Claude,
an AI assistant made by Anthropic, while we built this project. Claude wrote first drafts of
most of our code, tests, and documents, explained ideas we had not learned yet, and helped
check pull requests. We checked Claude's work with tests, reviews, and a hand calculation
(below), and we are responsible for all of it. The running app never calls an AI. Every use is
listed in [ai-log.md](ai-log.md).

## The app does not use AI

- The 4 stocks, the weights, and the explanation texts come from our own rules in
  `src/strategy.py` (report section 6). No AI chooses them.
- `requirements.txt` has no AI library, and neither `app.py` nor `src/` imports one. The app
  reads only `data/prices.csv` and `data/stocks.csv`, so it needs no internet.
- This follows section 1 of the project instructions: AI tools may help with coding,
  debugging, documentation, and learning, but the running app must not call an AI to build
  the strategy, pick stocks, or make recommendations.

## What Claude helped with

| Area | Examples (the log has every one) |
|---|---|
| Code | `src/models.py`, `src/data_loader.py`, `src/analysis.py`, `src/validation.py`, `src/comparison.py`, `src/strategy.py`, and `scripts/download_data.py` |
| Tests | the test files for these modules, for example `tests/test_analysis.py` (36 tests) |
| Documents | `data/README.md`, `docs/architecture.md` and its 2 diagrams, `README.md`, and first drafts of report sections and slides |
| Reviews | checking pull requests against `CONTRACT.md` before we merged them |
| Learning and planning | plain-English explanations of the formulas and of git, and plans for the last days |

## How we checked Claude's work

1. **Tests.** We ran `pytest` ourselves after each change. On `main`, 183 tests pass
   (unit 92, integration 8, acceptance 1, negative 75, regression 7), and they cover 99% of
   `src/`.
2. **Reviews.** We checked pull requests against `CONTRACT.md`, the functions and rules we
   agreed on before coding.
3. **A hand check.** We recalculated all 15 stock returns and all 3 portfolios from the price
   file in a spreadsheet, without our code. All of them matched
   ([calculation-verification.md](calculation-verification.md)).
4. **Our own words.** We read every AI draft of the report and slides and edited it before
   submitting.

## Problems our checks found

- `docs/architecture.md` first said that a new risk profile needed no change in
  `validation.py`. A review against the code found this, and Chelsea fixed it before merging.
- A review found that the app showed no clear message when a data file was missing or broken.
  Anahi added the message and 2 negative tests.
- Claude's data-cleaning code added 2 rules that `CONTRACT.md` did not ask for: an infinite
  price counts as missing, and a day where a stock still has no price is dropped. We kept both
  and explained them in [data/README.md](../data/README.md).
