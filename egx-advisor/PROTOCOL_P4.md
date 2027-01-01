# P4: the frozen surge rule on free 2010-2016 prices

Written 31 Dec 2026 before any return of the rule was computed on these prices. Only coverage, agreement between sources and the number of raw signals (about 1,100, before removing overlaps) had been seen.

**Rule.** S3-X3-N exactly as in PROTOCOL_P2.md: same entry, 10% stop, 40% target, 60 sessions, 2m EGP liquidity floor, 0.75% a side. No other variant is run.

**Prices.** Two public GitHub sets, not committed here:
- Yahoo: `georgesmichael1/egx-market-data`, 166 symbols. Main source.
- Investing.com: `BasmalaAboElhamed/EGX-Technical-AI-Agent`, 89 symbols. Confirmation.

Before 2010 their daily moves agree only about 25% of the time, so those years are not used. From 2010 to 2016 they agree 75% to 92%.

**Known bias.** Almost no company delisted before 2017 is in either set. This probably favours the rule against a deposit; its effect against the market is unknown. The test is therefore partial: it cannot clear the rule for real money by itself.

**Window.** Signals from 1 Jul 2010 to 14 Jul 2016. All prices end before 23 Oct 2016, where our own data starts. Trades still open then are dropped and counted.

**Daily moves above 21%** are beyond the daily limit. Main run: treated as a capital action with zero return. Check run: every trade that spans one is removed.

**Hurdle.** 14% a year for the days held. Central bank 91-day bill readings found by GPT: 14.75% (Jun 2012), 14.21% (2013), 10.64% (2014), 11.67% (2015), 13.96% (2016).

**Verdict.**
- *Supports*: at least 80 trades; mean excess over 14% above zero at one-sided 95%, clustered by signal month; mean excess over the market positive; both means positive on Investing prices, on the symbols common to both sources, and without the trades that span a capital action.
- *Fails*: on the main run the mean excess over 14%, or over the market, is zero or below. The rule is then not used with real money.
- *Inconclusive*: anything else.

Reported for information: target rate against any eligible stock-day, portfolios of 8 slots at 5% and 12.5%, results by year.

GPT reviewed this before the run. Its changes were adopted: window end, one-sided wording, common symbols, and the check on moves above 21%.

## Addendum: the main rule T2 on the same prices
Written after the surge result (it failed) and before any T2 return was computed on these prices. T2 exactly as in PROTOCOL.md: 5m EGP floor, market breadth above 50%, its own 1% round-trip cost. Same sources, window, 14% hurdle, checks and verdict wording as above. One run, no other variant.
