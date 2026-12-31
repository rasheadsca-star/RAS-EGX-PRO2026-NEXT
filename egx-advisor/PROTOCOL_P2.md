# Protocol P2: surge stocks (written before any P2 result was computed, 2026-12-28)

Requested by the owner: replace the current rule, if possible, with one that finds stocks likely to jump, because 30% a year is too little against a 22% risk-free deposit. T2 stays on paper, unchanged, as the baseline.

**Surge.** After buying, the highest close of the next 40 sessions is at least 30% above the entry close.

**What was known at the time.** Closes, highs, lows and volume only. The database has ex-dates of corporate actions but no announcement times, and no news, so neither may be used as a signal.

**Universe.** As P1, with median 20-session traded value of at least 2m EGP. Stocks that later delisted stay in.

**Execution.** Signal at close t, buy at close t+1 only if it is at most 5% above close t and the stock did not close 9.5% or more up (may be locked). Sell at the next traded close that is not 9.5% or more down (may be locked); written off at -20% if there is no trade in 15 sessions. Costs 0.25% commission + 0.50% slippage a side, about 1.5% round trip. Stress 0.25% + 1.0%.

**Data split.** Design: signals 2017 to 2022. Test: signals 2023 on, opened once, for one chosen variant. Earlier studies looked at 2020-2026 with other rules, so the test is not truly blind. Only sessions after 2026-12-28 are.

**Entries (4).**
- S1 volume breakout: close above the prior 55-session high, traded value at least 3 times its prior 20-session median, day return at least +3%.
- S2 tight base: S1, and the 20 sessions before the signal had a high-low range of at most 15%.
- S3 leader: 120-session return in the top 10% of eligible names, close within 5% of the 120-session high, above MA50.
- S4 probability model: logistic regression for P(surge) on features known at t (returns over 5, 20, 60 and 120 sessions, distance to 120-session high, 20-session range, volatility, value ratio, traded value, breadth). Refitted before each year on trades fully closed before it. Signal: the probability is in the top 5% of the training years.

**Exits (2).** X1: 10% below entry, or 15% below the highest close since entry, or 60 sessions. X2: close below the prior 20-session low, or 60 sessions.

**Market filter (2).** None, or breadth above 50%. In total 4 x 2 x 2 = 16 variants. No others.

**Choice.** In the design years only: at least 60 trades, then the highest lower bound (month-block bootstrap, 5%) of mean net return per trade above 22% a year for the days held.

**Portfolio.** 8 equal slots of 12.5%, at most 2 per sector, most liquid first, idle cash at zero. Also shown: idle cash at the deposit rate, and 5 slots of 20%.

**Passes only if, in the test years, all hold.**
1. At least 100 trades.
2. Mean net return above 22% a year for the days held, lower bound above zero.
3. Mean net return above the equal-weight market over the same days, lower bound above zero.
4. Surge rate of the signals at least 1.5 times that of all eligible stock-days.
5. Portfolio return of at least 32% a year with idle cash at the deposit rate, and still above 22% without its five best trades.
6. Portfolio drawdown at most 25% (provisional until the owner sets a limit).
7. Bootstrap chance that a year ends below zero at most 20%.
8. Criteria 2 and 3 keep a positive mean on Mubasher prices, and at stress cost.

If none passes, the finding is that this history does not support a surge strategy.

## Amendment A1 (before any P2 result was computed; owner's limits and GPT's review)
- **Owner's target:** at least 40% a year with a drawdown of at most 10%, read as portfolio limits. It replaces 32% and 25% in criteria 5 and 6. The per-trade reading is covered by a third exit, X3: 10% below entry, or 40% above entry, or 60 sessions. Variants are now 4 x 3 x 2 = 24.
- **Position size:** 8 slots; the size is the largest of 2.5, 5, 7.5, 10 and 12.5% of equity whose design-year drawdown stays within 10%. Idle cash earns 22% a year, the owner's bank figure. The hurdle for a trade is 1.22^(days/242) - 1.
- **Trade-off, for information only:** the return available at a 10% drawdown and the drawdown that goes with 40% a year, across sizes up to 25% a slot. It cannot make a variant pass.
- **Drawdown range:** resampled in 3-month blocks, one-year and test-length paths, with the chance of exceeding 10%.
- **S4:** a training row counts only if its 40-session outcome ended before the scored year began.
- **Selection:** the design-year p-value of the chosen variant is also shown corrected for 24 variants. The choice is saved before the test years are read.
- **Surge rate** is compared with eligible stocks on the same dates, as well as with all stock-days.
- **Stuck shares:** if there is no possible sale in 15 sessions the loss is 20% and the money stays locked until 60 sessions after the exit decision.
- **Chance of a losing year:** four test years cannot prove criterion 7; it is an estimate.
- GPT's forecast before results: S2 strongest, no variant passes everything. Mine: the same on passing; S1 or S3 best.

## Amendment A2 (after the first test results; the owner clarified the target)
The owner's 10% loss against 40% or more profit is per trade, not for the portfolio, and there is no portfolio limit. So exit X3 is the main design. This was written after the test years had been opened, so it is weaker evidence than A1.
- The main variant is the X3 variant that the original design-year rule ranks first: S3-X3-N. It is not re-chosen from test results.
- Reported: how often 40% comes before -10%, how long it takes, and how much worse than 10% the real loss is. The same exit on every eligible stock-day shows what the entry adds.
- Portfolio: 8 slots of 12.5% (all capital in use) and of 5%, against 22% a year.
- Fixed sensitivities, which cannot pass or replace the main variant: (a) a 240-session limit in place of 60; (b) after +40%, hold with a 15% trailing stop; (c) resting orders at the stop and target prices, using the day's high and low, with the stop assumed first if both are touched.
- Criteria 1 to 3 and 8 still decide. 4 to 7 are reported.

## Amendment A3 (after A2 results; the owner accepted 10%/40% as a starting point to compare with a few alternatives)
Entry S3, no market filter. Stop 10% or 15%; at +40% sell, or hold with a 15% trailing stop; limit 60 or 240 sessions: 8 designs. Three with the 10% stop were already run under A2, five are new. The design-year rule (highest lower bound over the bank) picks one, and the test years, already seen for this entry, are then reported. No design is added after this. Total tried in P2: 24 variants + 3 sensitivities + 5 = 32.

## Correction A4 (after results)
GPT's independent recompute showed that this code charged the P2 trading cost twice (3% a round trip instead of the 1.5% written above). It was corrected and everything rerun. The same variants are chosen. P1 is not affected: its formula charges the stated 1%. No rule changed.

> Note, 31 Dec 2026: the price base holds almost no data for delisted stocks, so these results cover surviving companies only. The rule later failed on 2010-2016. See RESULTS_P4.md.
