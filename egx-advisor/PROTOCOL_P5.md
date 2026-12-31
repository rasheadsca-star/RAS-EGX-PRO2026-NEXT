# P5: spreading money across cash, equity funds and gold (frozen 31 Dec 2026, before any mix return)

Rasheed asked for another way with GPT, then for equity funds, gold funds and real-estate funds. GPT and Claude listed ideas independently. GPT: earnings surprise, free-cash-flow value, cash takeover offers. Claude: a cash core with a small equity share, monthly index/cash switching, low volatility. The stock-picking ideas need dated results or delisted stocks that we do not have, so they wait. This test counts as 4 new variants on top of the earlier 32.

## Mixes (four, no others)
A 80% cash, 10% equity, 10% gold. B 60/20/20. C one third each. D is B, but the equity share sits in cash while the EGX30 month-end close is below its 10-month average. The signal acts one full month later, so no price is used in hindsight.
Rebalanced every December.

## Data, September 2005 to October 2026, monthly (the free dollar rate ends in October)
- Cash and bank yardstick: mean of the two clean money-market funds that exist from August 2005 (COF, MYY), real unit values after fees.
- Equity: mean of all funds in the free set that behave like equity funds (monthly standard deviation at least 5%, correlation with EGX30 at least 0.75), real unit values. The classification uses no return level. Closed funds and cash distributions are missing.
- Gold: monthly dollar gold times the official dollar rate, less 1.5% a year. Checked against the AZG fund since 2023. Official rates lag the street price before each devaluation.
- Second yardstick: 91-day bills (World Bank lending rate minus risk premium to 2012, June readings from central bank bulletins for 2013 and 2014, then the IMF series copy), less 20% tax from 2009.
- Cost: 2.25% on every purchase of equity or gold, including the first.
- Real-estate funds: too young or too few prices, so described and not tested.

## Verdict per mix
- **Passes** if all hold: (1) at least 2 points a year above cash over the whole period; (2) above cash with Nov 2016, Mar 2022, Oct 2022, Jan 2023 and Mar 2024 removed; (3) above cash in both halves; (4) above cash in at least 70% of 36-month windows (descriptive, windows overlap); (5) worst month-end fall no more than 15%; (6) above taxed bills over the whole period; (7) mean monthly excess over cash positive at p below 0.0125, one-sided, 12-month block bootstrap (0.05 split over four mixes).
- **Promising, unproven** if 1 to 6 hold and 7 does not.
- Otherwise **fails**. Also reported, without changing the verdict: worst calendar year, worst 12 months, a zero gold return check, and the index with no dividends in place of the funds.
GPT agreed to the mixes and asked for the delayed signal, the multiple-test correction, the bills yardstick and the closed-fund caveat. It preferred local gold prices from central bank bulletins; those are not collected here.
