# AI-use log

| Date       | Who   | Task | Tool   | What the AI helped with                                               | What we checked or changed                                                     |
| ---------- | ----- | ---- | ------ | --------------------------------------------------------------------- | ------------------------------------------------------------------------------ |
| 2026-11-23 | Henry | H1   | Claude | Step-by-step guide for setting up the repository                      | Ran every command myself and checked each result                               |
| 2026-11-23 | Henry | H1   | Claude | Wrote src/models.py from CONTRACT.md                                  | Checked fields against CONTRACT.md; ran Check 1 and Check 2                    |
| 2026-11-23 | Henry | H1   | Claude | Wrote the 6 stub files from CONTRACT.md                               | Ran the import check and streamlit run app.py                                  |
| 2026-11-23 | Henry | H1   | Claude | Wrote tests/test_models.py (3 tests)                                  | Ran pytest: 3 passed                                                           |
| 2026-11-24 | Henry | Plan | Claude | Updated our master plan from the Nov 24 class: the professor's requests, decisions D17 to D22, the 9-slide split, and new CONTRACT.md, CLAUDE.md, and pytest.ini in the Claude kit | Uploaded the three files myself (5b84e13); the strategy (D7, D8) and D20 are left for the team to decide |
| 2026-11-24 | Henry | H3 | Claude | Checked my repo against the Nov 24 Claude kit: the 3 uploaded files matched, but 2 setup steps were missing (the unit marker line and pytest-cov) | Removed Claude's patch and made the fixes by hand, plus the .gitignore lines (565c389, c141b29) |
| 2026-11-24 | Henry | H3 | Claude | Found that numpy 2.5.5 needs Python 3.12 or newer (pip install fails on 3.11) and changed "Python 3.11" in 4 places in the plan | My .venv uses Python 3.15.2 |
| 2026-11-24 | Henry | Team | Claude | Drafted the team message for the day: reviews for pull request #2, setup updates, and the 9 PM agenda | Sent it to the team myself |
| 2026-11-24 | Henry | H3 | Claude | Part A: wrote PriceProvider and YahooFinanceProvider.fetch() in src/data_loader.py | The real download in Part B used it and worked (e4b52d7) |
| 2026-11-24 | Henry | H3 | Claude | Part B: helped finish scripts/download_data.py (I typed most of it) | Ran it myself: 252 trading days (2025-11-18 to 2026-11-18), 0 missing prices, all 15 sector labels as expected (390e646) |
| 2026-11-24 | Henry | H3 | Claude | Part C: wrote clean_dataset() (5 cleaning steps), CsvProvider, load_dataset(), and the DataError checks | Noted the 2 rules beyond CONTRACT.md's wording (step 5, infinite prices) in data/README.md (6cc0ee7) |
| 2026-11-24 | Henry | H3 | Claude | Part D: wrote tests/test_data_loader.py (21 tests: unit 8, negative 10, integration 2, regression 1) and removed a read_csv option that pandas 3.1 deprecates | Ran pytest: 24 passed (4473427) |
| 2026-11-24 | Henry | H3 | Claude | Part E: wrote data/README.md (source, window, tickers, cleaning steps, how to download again, corrections) | Its download facts come from my run in Part B (4636776) |
| 2026-11-24 | Henry | H3 | Claude | Wrote today's rows in this log from our chat notes | Read every row before committing |
| 2026-11-27 | Henry | Git | Claude | Explained why my pull requests could not merge (the review rule, and the AI-log conflict) and gave the merge steps | Merged #2, #3, and #6 myself |
| 2026-11-27 | Henry | H5 | Claude | Checked Chelsea's C3 pull request against CONTRACT.md (tests, markers, coverage, boundaries) and drafted my review comment | Merged #5 after reading the review |
| 2026-11-27 | Henry | H4 | Claude | Wrote src/analysis.py and tests/test_analysis.py (36 tests), with each formula explained in plain English | Ran pytest myself: 124 passed on main (#6) |
| 2026-11-28 | Henry | H5 | Claude | Checked Chelsea's C2 pull request (strategy rules, tests, markers, and the picks on our real data) and drafted my review | Merged #7 after reading the review |
| 2026-11-28 | Henry | Team | Claude | Explained what a code freeze is and helped me write the plan for the last days | Sent the plan to the team myself |
| 2026-11-29 | Henry | H5 | Claude | Checked Chelsea's C5 architecture docs against the code, after I had approved them too early | Found two problems (app.py shows no clear message for a broken data file, and the PROFILES row was wrong); asked Anahi and Chelsea to fix them before C5 is merged |
| 2026-11-29 | Henry | H6, H7 | Claude | Drafted report sections 1-5 and 10, with Tables 1 and 2, in our shared report doc | Claude rechecked every number on main; I read every section and changed the wording to my own |
| 2026-11-29 | Henry | H8 | Claude | Drafted slides 1 and 4, their speaker notes, and likely questions in our deck | I rehearsed the notes and changed the wording to my own |
| 2026-11-29 | Henry | Log | Claude | Wrote the Nov 27 to 29 rows in this log from our chat notes | Read every row before committing |
| 2026-11-30 | Henry | H5 | Claude | Re-checked Anahi's error-message fix, Chelsea's C5 fix, and the C8 README: merged all three in order in a test copy (183 tests passed, 99% coverage) and checked slide 3's function names against the code | Approved and merged the three pull requests myself, then ran pytest on my MacBook Pro |
| 2026-11-30 | Henry | Log | Claude | Wrote the Nov 30 rows in this log from our chat notes | Read every row before committing |
| 2026-11-27 | Anahi | A1   | Claude | Wrote src/validation.py and tests/test_validation.py from CONTRACT.md | Pasted them in myself, fixed a missing comma and a typo, ran pytest: 49 passed |
| 2026-11-27 | Chelsea | C3 | Claude | Wrote src/comparison.py and tests/test_comparison.py from CONTRACT.md | Ran pytest: 67 passed |
| 2026-11-28 | Chelsea | C1, C2 | Claude | Proposed the strategy rules (D7, D8) and wrote src/strategy.py and tests/test_strategy.py | Ran pytest: 177 passed; checked the picks against the rules |
| 2026-11-28 | Chelsea | C5 | Claude | Wrote docs/architecture.md and the two diagrams | Checked every function and error against the code |
| 2026-11-28 | Chelsea | C6 | Claude | Drafted report sections 6, 7, and 11 | Checked the numbers and claims against our code |
| 2026-11-29 | Chelsea | C8 | Claude | Wrote README.md from the repo, requirements.txt, and data/README.md | Checked the setup commands, versions, and every link |
| 2026-11-28 | Anahi | A2 | Claude | Wrote app.py and tests/test_app.py from CONTRACT.md | Typed them in myself; fixed start_date, the Company column, and typos; pytest: 181 passed |
| 2026-11-28 | Anahi | A3 | Claude | Drafted docs/acceptance-criteria.md (R1-R8, AC1-AC8) | Checked every test name and message against the code |
| 2026-11-28 | Anahi | A5 | Claude | Drafted docs/test-results.md from the pytest output | Ran the app myself for each criterion and took the screenshots |
| 2026-11-28 | Anahi | A6 | Claude | Built the calculation-verification spreadsheet and write-up | Compared the app's numbers with the spreadsheet myself; all matched |
| 2026-11-28 | Anahi | A8, A9 | Claude | Wrote the Loom script and slides 3, 8, and 9 | Checked the numbers against the app and test results |
| 2026-11-29 | Anahi | A2 fix | Claude | Added DataError and ValueError messages in app.py with 2 tests | Checked the 2 tests fail without the fix and pass with it; pytest: 183 passed |
| 2026-11-30 | Anahi | A7 | Claude | Drafted report sections 8 and 9 and my reflection | Rewrote them in my own words |
