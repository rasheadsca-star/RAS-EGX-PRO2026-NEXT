# Results of protocol P2: surge stocks (2026-12-28)

**Verdict: not passed, paper only.** The rule picks better than chance, but it did not prove an edge over the bank in the design years, nor over the market in the test years. All figures use the corrected cost of 1.5% a round trip (A4); the first run charged 3%.

## What came before past surges (2017-2022)
A surge is +30% within 40 sessions. It followed 13.7% of eligible stock-days.

| sign | chance of a surge | no surge followed |
|---|---|---|
| wide 20-session range (over 40%) | 24.8% | 75% |
| S3 leader near its high | 21.5% | 79% |
| 55-session breakout | 19.5% | 81% |
| S1 breakout with 3x value | 18.2% | 82% |
| 3x value alone | 13.7% | 86% |
| S2 tight base then breakout | 8.9% | 91% |

S4, the probability model, reached 29.4% on 2019-2022 but lost to the bank once stops and costs were counted.

## Main design: stop 10%, target 40%, 60 sessions (S3-X3-N)

| | 2017-2022 | 2023-2026 | Mubasher, 2023 to July 2026 |
|---|---|---|---|
| trades | 258 | 336 | 352 (341 with dividends) |
| 40% reached first | 22.9% | 24.1% | 21.6% (22.0%) |
| stopped | 57.0% | 52.1% | 53.7% (51.9%) |
| mean net | +4.1% | +7.2% | +6.6% (+7.5%) |
| above 22% a year, lower bound | +1.6%, -2.3% | +4.6%, +1.4% | +3.9%, +0.8% (+4.8%, +1.8%) |
| above the market, lower bound | +4.2%, +1.9% | +1.7%, -0.1% | +0.8%, -1.1% (+1.4%, -0.8%) |

- Over all years 23.6% reach the target (median 23 sessions). Break-even with the bank needs about 18.4%. Buying any eligible stock with the same exit reaches it 15.6% of the time.
- The real loss at the stop averages 13.5% after costs; 22% of stopped trades lost over 15% before costs; the worst lost 41%. Longest losing run: 13 trades. No trade of 2018 or 2019 reached the target.
- With resting stop and target orders inside the day, the edge over the bank falls to +1.1% (lower bound -0.7%).
- Criterion 3 fails in the test years by a small margin. The test years had already been opened for this entry, and the equal-weight market rose 49% a year in them.

**Portfolio against 22% a year, idle cash at 22%, 2017-2026**

| slots | return | drawdown | losing years |
|---|---|---|---|
| 8 of 5% | 26.4% | 8.0% | none |
| 8 of 12.5% | 30.0% | 34.8% | 2018, 2019 |

At 12.5% the resampled chance of a losing year is about 14%, and of a year below 22% about 41%.

## Alternatives
Stop 10% or 15%, sell at 40% or trail, 60 or 240 sessions. The design-year rule keeps 10% / 40% / 60. None is proven there (best p 0.21 before correction for 32 variants). In 2023-2026 the 240-session versions beat the bank clearly, but in 2017-2022 they did not, so they are not adopted on hindsight.

The earlier reading, 40% a year with a portfolio drawdown of at most 10%, was met by none of the 24 variants at 5% or 12.5% a slot, even in hindsight.

## Checks and limits
- GPT recomputed S3-X3 with its own code: the same 598 trades and the same shares of targets, stops and time exits.
- The app's engine matches the Python study on 596 of 598 trades.
- Test years are not blind; earlier studies used them. Only sessions after 2026-12-28 are unseen.
- Prices and volume only: no news or disclosure times. History is mostly from one unofficial source.

> Note, 31 Dec 2026: the price base holds almost no data for delisted stocks, so these results cover surviving companies only. The rule later failed on 2010-2016. See RESULTS_P4.md.
