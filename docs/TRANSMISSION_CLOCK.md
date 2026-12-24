# Exploratory clock decomposition · 24 Dec 2026

Added after the six frozen tests were run, before estimating the decomposition. Does a daytime copper move precede US trading moves, or does the association sit in the overlapping close-to-open interval? Separate diagnostic, not a replication of X4.

Use the same official CU leader and SMH, SPY unadjusted intraday closes. Use Tue–Fri Shanghai dates in 2018 through June 2025 with the preceding calendar day an SHFE session, and exact US prices Monday–Thursday on that preceding day and on the Shanghai date. Require all endpoints with positive volume. This deliberately avoids weekends, early US closes and missing sessions. Calendar dates are local to each exchange.

CU daytime = 09:05 to 15:00 Beijing, using bars starting 09:00 and 14:55. US late = preceding calendar day's 13:05 to 16:00 ET, entirely after Shanghai night trading. US gap = previous 16:00 to 09:35 ET, overlapping Shanghai daytime and including the opening five minutes. US remaining = 09:35 to 16:00 ET. Also compute gap + remaining. US bars start one minute before endpoints. Use within-file price ratios, including distributions in price changes without reinvestment. Exclude sessions with a change in the SMH historical price scale by checking the split dates. Use exact log returns. No substitution or imputation.

1. For each US response (gap, remaining, sum), regress SMH on daytime CU controlling for corresponding SPY and both prior late returns. For an additive decomposition, also use identical RHS with gap and remaining SPY together in all three. Conditioning on future SPY is descriptive only.
2. For the reverse strictly ordered comparison regress CU daytime on prior late SMH and late SPY. Do not control for information observed after the US close.
3. Allow intercept and all slopes to change on 2022-11-30 SHFE. Same HAC as primary, unadjusted intervals. US gap tabulation cannot order news, its span includes copper's measurement window. Only the remaining US return and reverse comparison have non-overlapping windows.
