# Results of protocol P1 + A1 (run 2026-12-28)

Database: R26 `egx_central.sqlite`, sha256 `eeab52c903955e064da337b9d640459beef8a55feab079497465c9f7b25879ec`. Signal years 2020-2026, net of about 1% round trip.

| | trades | win rate | mean net | lower bound | excess over market | positive years |
|---|---|---|---|---|---|---|
| T2 55-session breakout, breadth > 50% (used in the app) | 1,097 | 44.8% | +6.84% | +1.90% | +2.10% | 6/7 |
| T1 same, no breadth filter | 1,134 | 44.7% | +6.90% | +2.06% | +2.13% | 6/7 |
| P1 probability model | 1,223 | 47.6% | +0.91% | -0.99% | +0.30% | 4/7 |
| B1 R26 near-high rule | 2,093 | 44.0% | 0.00% | -0.89% | +0.05% | 4/7 |
| H1 control: +3% target, -10% stop | 11,205 | 66.5% (target hit 71%) | +0.05% | -1.05% | +0.04% | 2/7 |

T1 and T2 meet every acceptance criterion. GPT recomputed both from the specification with its own code, without being told these numbers: same trade counts, means and medians.

**Why the status is still PAPER.** Added after seeing the results, and stricter than the protocol:
- Portfolio with risk limits: 7.1% a year, max drawdown 12.1%, about 28% invested on average. With idle cash at an approximate central-bank deposit path it makes 20.4% against 18.0% for cash alone. Bootstrap probability that this gap is zero or negative: about 25%.
- Net of the deposit rate, the mean trade is +3.8% with a lower bound of -0.8%.
- The top 5% of trades supply about 73% of the summed return. 2018 and 2019 lost money (T1).
- Dropping trades that cross a price adjustment lowers T1's excess to +1.5%, lower bound -0.2%.
- Random eligible stocks on the same dates with the same exit made +4.0% per trade, so more than half of the result is market direction.
- T2 was preferred over T1 after seeing the results, for its lower drawdown; their returns are practically equal.
- P1's probabilities are poorly calibrated at both ends (predicted 73%, realised 47% in the top bin), so the app shows group frequencies, not per-stock probabilities.
- History before 29 Oct 2026 is about 95% single-source and unofficial, and had been examined in earlier studies.

**Go-live gate.** 100 closed, market-approved paper trades whose mean net return beats a 20% annual deposit with 95% one-sided confidence.
