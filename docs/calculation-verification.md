# Calculation verification (task A6)

**Result: every number the app shows matched our independent spreadsheet check.** 15 of 15 stock returns and 3 of 3 portfolios matched, with no difference larger than $0.01 or 0.01%.

## Method

We checked the app's numbers without reading the code. The spreadsheet is `docs/calculation-verification.xlsx`.

1. **Prices.** We copied `data/prices.csv` into the spreadsheet: adjusted closing prices for 15 stocks, 2025-11-18 to 2026-11-18, 252 trading days, no missing prices.
2. **Stock returns.** For each stock, the spreadsheet takes the first and last adjusted close and computes (last − first) ÷ first. We compared each result with the return shown in the app's stock table.
3. **Portfolios.** We ran the app with **$10,000** for each risk profile and typed the app's weights, dollars and results into the spreadsheet. For each profile, the spreadsheet then recomputes:
   - each stock's dollars = weight × amount, and checks that the total is exactly $10,000.00
   - portfolio return = Σ (weight × stock return)
   - estimated final value = amount × (1 + portfolio return), rounded to cents
   - the equal-weight return (the same 4 stocks at 25% each) and its final value
   - the difference between our suggestion and equal weight
   - the −10% scenario: loss = 10% × amount, and remaining value = amount − loss
4. **Pass rule.** A value passes if it is within $0.01 for money, or 0.01% for a return. The app shows returns rounded to 2 decimals, so small return differences (under 0.005%) are only rounding.

In the spreadsheet, blue numbers were typed in from the app and black numbers are formulas.

## Results

### Stock returns (Returns tab)

All 15 match. For example, AAPL: ($352.45 − $266.51) ÷ $266.51 = 32.25%, the same in the app and the spreadsheet. The highest return is COP (54.18%), and the lowest is ORCL (−47.66%).

### Portfolios for $10,000

| Profile | Stocks (weight) | Portfolio return | Final value | Equal-weight return | Equal-weight value | −10% loss / remaining | Match? |
|---|---|---|---|---|---|---|---|
| Conservative | PFE 30%, JNJ 25%, AAPL 25%, CVX 20% | 30.99% | $13,098.99 | 32.05% | $13,205.33 | $1,000.00 / $9,000.00 | Yes |
| Balanced | JNJ 35%, COP 25%, MRK 20%, AAPL 20% | 43.21% | $14,320.68 | 43.23% | $14,323.06 | $1,000.00 / $9,000.00 | Yes |
| Growth | COP 40%, MRK 30%, EOG 20%, AAPL 10% | 47.21% | $14,721.10 | 43.62% | $14,361.56 | $1,000.00 / $9,000.00 | Yes |

The dollars add up to exactly $10,000.00 for every profile, and the weights add up to 100%.

## What we noticed

- **Equal weight did slightly better than our suggestion for Conservative (−$106.34) and Balanced (−$2.38).** This isn't a calculation error. Those profiles put more money in calmer stocks, which gave up some return in this particular year. For Growth, our suggestion beat equal weight by $359.54. This is a good example of the trade-off between risk and return to explain to users, and it shows that past results do not predict the future.
- **The −10% loss is always $1,000.00, whatever the weights.** When every stock falls by the same 10%, the whole portfolio falls exactly 10%.
