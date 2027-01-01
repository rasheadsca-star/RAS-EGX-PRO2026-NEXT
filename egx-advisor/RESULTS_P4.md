# P4 results: both frozen rules on 2010-2016 (31 Dec 2026)

Verdict under PROTOCOL_P4.md: **both fail.** Neither is used with real money.

| | trades | mean net per trade | over 14% a year (95% lower bound) | over the market (95% lower bound) |
|---|---|---|---|---|
| Surge S3-X3-N, Yahoo (main) | 136 | -4.9% | -6.6% (-9.9%) | -0.8% (-3.0%) |
| Surge, Investing | 116 | -4.0% | -5.9% (-8.9%) | -1.8% (-3.7%) |
| T2, Yahoo (main) | 117 | -5.9% | -7.9% (-13.1%) | -0.8% (-2.7%) |
| T2, Investing | 80 | -6.2% | -8.1% (-15.0%) | -0.3% (-3.3%) |

- The sign is the same on the common symbols and without trades that span a move above 21%. Common T2 samples are small (62 and 78).
- Surge: 8.1% of trades reached +40%, against 7.8% for any eligible stock-day. 67.6% were stopped, with an average stopped loss of 14.9%.
- Surge portfolio, idle cash at 14%: 8 x 5% made 6.4% a year with an 11% drawdown; 8 x 12.5% lost 4.7% a year with a 46% drawdown.
- 21 surge signals on Yahoo and 56 on Investing had no completed trade before the data ended or stopped, and are left out.
- Harness check: the same code on the same public sources for 2017-2022 gives 261 and 221 surge trades, 22.6% reaching the target, +3.6% and +3.9% mean net. Our own base gives 266, 22.6% and +4.0%. The failure is not caused by the source.

## Correction to P1 and P2
PROTOCOL.md and PROTOCOL_P2.md say delisted stocks stay in the universe. In practice our price base holds only a few rows for them (GTHE has 12 closes, none with volume; ESRS is the only one with a usable run). None of the 598 surge trades is in a stock that was later delisted. So the 2017-2026 results also cover surviving companies only. GPT confirmed the gap in the original R26 package.

## What it means
The gains of 2017-2026 did not exist in 2010-2016, even against the market and on surviving companies. The most likely reading is that they belonged to the later market, not to the rule. It is not proof that the rules will lose from here.

GPT read these figures on 31 Dec 2026 and agreed with the verdict. It did not recompute them. It asked to record that the harness check has 221 trades on Investing against 266 on our base: that source covers fewer companies (98 symbols).
