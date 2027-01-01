# P6: profit growth plus price strength (frozen 1 Jan 2027, before any return)

One rule, variant number 37. Designed by Claude, edited by GPT before freezing.

## Data
Official EGX results notices, January 2022 to October 2026, with publication time, net profit and comparative profit, from a free third-party archive. Rasheed approved it for personal research without republishing. No notice, row or per-company extract goes into this repository or the app. 6,744 of 6,835 notices parse. The other 91 mostly lack a comparative, because the company or its statement is new. Prices are the R26 base.

## Rule E1
- Event: the first notice for a company and period. Later notices for the same period are ignored. On the same day the consolidated one is used. Period and comparative must be one year apart and come from the same notice, so basis and unit match. Published 1 to 150 days after the period ends. Both profits positive.
- Growth in the top 30% of such events published in the previous 120 days, strictly earlier days, at least 60 events.
- Price: 120-session return above the median of eligible stocks, close above the 50-session average, and the S3-X3 liquidity filter.
- Signal at the close of the first session after the publication day. Entry, limits, costs, halts and exits exactly as S3-X3-N: next close, -10% stop, +40% target, 60 sessions, 0.75% a side.
- Control: strong stocks that published growth outside the top 30%. Each E1 trade is compared with control trades signalled within 15 sessions in the same half by traded value. Sector matching would leave too few and is not done.

## Verdict
**Passes** only if all hold: at least 80 closed trades; mean excess over 22% a year positive at p below 0.00135 (0.05 over 37 attempts), clustered by signal month; mean excess over the market and over the matched control positive at p below 0.05; both halves (split 1 July 2024) positive over bank and market; still positive over both without the best five trades; portfolio of 8 slots of 5% above 22% a year with a fall below 15%.
**Promising, unproven** if everything holds except that the bank p-value lies between 0.00135 and 0.05. Otherwise **fails**.
Also reported: 12.5% slots, excess over a real money-market fund.
A pass is not enough for real money. These prices have been seen by earlier variants, long-delisted stocks are missing, and a forward paper check would still be needed.
