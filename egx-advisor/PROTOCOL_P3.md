# P3: go-live condition for the surge rule (PROPOSED, 31 Dec 2026)

Status: superseded. The rule failed the unseen test on 2010-2016 (RESULTS_P4.md), so it is not a candidate for real money. Kept as a template for a future rule.
The rule is S3-X3-N exactly as frozen in PROTOCOL_P2.md. Nothing is tuned or rerun on 2017-2026.

## Step 1: one unseen test (only if complete data arrives)
- Data: daily prices of every EGX listed share, 2007 to 22 Oct 2016, with later delisted companies, capital actions and halts. Our own data starts 23 Oct 2016.
- Completeness is judged before any return is computed. If delisted companies are missing, or the frozen rule yields fewer than 150 closed trades, the test is not run or is void, and step 3 is the only route.
- Liquidity floor stays at 2m EGP nominal. Cost stays 0.75% a side.
- Pass: mean net return over the 91-day treasury bill average yield of the time, for the days held, is above zero at one-sided 95%, clustered by signal month (Student t); and mean excess over the equal-weight eligible market is positive.
- Run once. A fail ends the rule for real money.

## Step 2: execution check, then a small stage
First 30 closed paper trades of the 8 x 5% paper portfolio: mean net return positive, portfolio return above the bank for the same period, drawdown under 10% with open positions marked, no execution breach. This does not prove an edge.
Then a small amount only, capped by Rasheed, 5% of that amount per trade.

## Step 3: full condition
- Looks at 100 and 200 closed paper trades by closing date. Confidence at each look 97.7%, so a rule with no edge passes about 5% of the time overall.
- Pass: mean excess over the bank (22% a year, updated if the bank rate changes) proven at that level; mean excess over the market positive; 8 x 5% portfolio above the bank and drawdown under 15%.
- Drop: drawdown reaches 15%; or the 95% upper bound of the excess over the bank is below zero at a look; or no pass at 200.

The route is chosen by data availability before any result, so there is no second chance to pass.

## Expected behaviour (research/surge_gate.py, surge_gate2.py; months of 2017-2026 resampled in 3-month blocks)
| | time at the 2023-2026 signal rate | history repeats | half the edge | no edge |
|---|---|---|---|---|
| Step 1, about 250 trades | once data arrives | 48% | 19% | 5% |
| Step 2, 30 trades | about 6 months | | | |
| Step 3, 100 then 200 trades | about 16 then 30 months | 30% | 13% | 5% |

These assume the past edge was real. It was picked from 32 variants, so the true figure is probably lower.

## GPT's review (31 Dec 2026)
Agrees with the unseen test, the nominal liquidity floor and 97.7%. Asked for the portfolio-above-bank and no-breach terms in step 2, and for one route to be fixed in advance; both adopted. Disagrees with the small stage: it wants no real money before step 3 passes, because the older market may differ. It also has no complete prices before 23 Oct 2016.
