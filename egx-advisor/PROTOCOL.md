# EGX Advisor: test protocol P1 (written before any result was computed, 2026-12-28)

**Data.** R26 `egx_central.sqlite` (sha recorded in the result file). Total-return close = `close*adj`.
All history up to 2026-11-05 has been looked at by earlier studies, so walk-forward results are
*pseudo* out-of-sample. Only sessions after go-live are truly unseen.

**Universe at signal date t (known at t only).** Traded that day; median 20-session traded value >= 5m EGP;
at least 60 valid closes in the last 70 sessions; no |daily total-return move| > 21% in the last 20 sessions (data error guard).

**Execution.** Signal at close t. Buy at close of t+1, only if that close is <= 5% above close t and the
stock did not close >= 9.5% up on t+1 (may be locked at limit). Exits are decided on closes and executed at the NEXT
close the stock trades. A name with no further price is written off at -20% from its last price.

**Costs.** 0.25% commission + 0.25% slippage per side (about 1.0% round trip). Stress: 0.375% + 0.375%.

**Candidates (fixed, no tuning after results).**
- T1 trend: close > prior 55-session high and > MA50. Exit: close < prior 20-session low, or 60 sessions.
- T2 = T1 only when breadth (share of eligible names above their MA50) > 50%.
- B1 R26 near-high rule, target/stop +8% / -5%, max 15 sessions.
- P1 probability model: logistic regression on 10 standardised features known at t, fitted only on
  trades whose exit precedes the test year, isotonic-calibrated on the last training year. For each of the target/stop pairs
  (+5/-5, +8/-5, +10/-5, +10/-7, +15/-7; max 20 sessions) estimate P(target first), P(stop first) and expected net return.
  Take the pair with the highest expected net return; signal only if that expectation > 0.
- H1 "high hit rate" control: +3% / -10%, same universe. Shows what a high hit rate alone is worth.

**Test years.** 2020 to 2026, each year scored by a model that has seen only earlier data.

**Portfolio.** 100,000 EGP. Max 8 positions, max 12.5% each, risk per trade 1% of equity, max 2 per sector. New buys stop
while drawdown > 10%, at half size until it is below 5%. Cash earns 0 (conservative; deposits are a separate hurdle).

**Acceptance: all must hold, otherwise the app shows NO TRADE for that strategy.**
1. >= 200 test trades.
2. Mean net return per trade > 0 and lower bound of the month-block bootstrap > 0, one-sided 5%/4 (four candidates).
3. Mean net return > equal-weight universe over the same holding windows.
4. Net positive in at least 5 of the 7 test years.
5. Mean still > 0 at stress cost.
6. Portfolio max drawdown <= 20%.
7. For P1: predicted and realised hit rate differ by <= 5 points in every probability bin with >= 50 trades.
