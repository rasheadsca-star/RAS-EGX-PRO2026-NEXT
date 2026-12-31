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

**Second price source (added after the results, 2026-12-28).** Same rule, 217 symbols present in both sources, signals July 2022 to July 2026. One-sided 95% lower bounds.

| prices | trades | mean net | excess over market | lower bound |
|---|---|---|---|---|
| R26 | 844 | +8.42% | +1.52% | +0.43% |
| Mubasher | 883 | +7.27% | +0.67% | -0.65% |
| Mubasher with cash dividends | 894 | +7.79% | +0.92% | -0.41% |

The positive mean holds on the second source; the edge over the market is not distinguishable from zero. The 174 trades of 2020-2021 have no second source, and the independence of the two sources is not proven.

**Go-live gate (hurdle set to 30% a year by the owner, 2026-12-28; it was 20%).** The first 100 closed, market-approved paper trades must have a mean net return above 30% a year for the days held, with 95% one-sided confidence. It is judged once.
- The first version treated trades as independent. In 3,000 paths resampled in six-month blocks, with the true edge set to zero, that passed 11.3% of the time instead of 5%. Clustering by signal month with Student t passes 4.0%, so the app now uses that.
- If the rule repeats its history it passes in about 9% of paths. The eight-position portfolio made 30% or more in 3.6% of one-year windows, idle cash at zero. The gate is a per-trade test; passing it does not mean 30% a year on capital.
- "First 100" is by closing date. Losers close sooner, so this leans against the rule (about -2 points on the mean).

**Dropping the rule.** Any of: paper portfolio 18% below its peak; at 100 or 200 closed trades, the upper confidence bound of the excess over 30% a year, or over the market, at or below zero (98.75% each, because four tests share 5%); failure of the protocol criteria on complete official prices. Between 100 and 200 trades the rule is only watched; a miss at 100 cannot become a pass.

> Note, 31 Dec 2026: the price base holds almost no data for delisted stocks, so these results cover surviving companies only. The rule later failed on 2010-2016. See RESULTS_P4.md.
