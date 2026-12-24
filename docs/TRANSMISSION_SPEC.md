# Intraday transmission study · frozen 24 December 2026

Separate follow-up motivated by the previously observed daily X4 result. The sample overlaps previous research. This is a timing test of semiconductor equities and copper futures, with no claim to identify AI demand or causal effects. The approved daily specification stays unchanged.

## Data and clock

Use 2018-01-01 through 2025-06-30 by **SHFE trading date**, limited by the public contract archive. Each SHFE evening begins on the previous SHFE trading date (Friday for a normal Monday). Select the highest official previous-session open interest CU contract, earlier expiry on ties. Use only actual bars. Holiday closures and suspended nights have no imputation. Use Shanghai local bar starts plus 5 minutes and Syncster UTC minute starts plus 1 minute, converted to America/New_York. Compare contract 14:55 bar closes with official closes and US session closes with archived Yahoo quotes for quality control. Check bar timing before estimation.

Use the common 09:30–12:00 ET window year-round to avoid daylight-saving changes in available overlap. Endpoints are exact bar closes with positive volume and price. No fills. For each US day at five-minute t from 09:40 through 11:30 ET inclusive take CU, SMH and SPY log returns over (t−5,t] and CU and SMH returns to t+5, t+15 and t+30, retaining complete rows. Never cross a session or contract. Post begins with SHFE date 2022-11-30, as in the original project. Check the US calendar cutoff separately.

## Decisions specific to this follow-up

Use actual Shanghai futures instead of the sparsely traded CPER fund. SMH is the liquid semiconductor proxy, SOXX a check. SPY controls for broad US equity moves. Intraday log ratios within one session cancel split and dividend adjustment factors. Prices need no overnight adjustment. Timestamped public third-party bars have no exchange guarantee. Report coverage and limitations.

## Estimation

For each direction regress the response on the source's current five-minute return, the target's current return, SPY's current return and time-of-day fixed effects, all interacted with Post including intercepts. Do not condition on future factors in a timing test. Report raw slopes per 1% source move, pre, post and change, with two-sided 95% intervals. Bartlett Newey–West on scores summed by US session, floor(4(D/100)^(2/9)) daily lags, normal critical values. This permits arbitrary dependence within days and addresses overlapping horizons. No small-sample scaling.

Six primary changes, Holm familywise 5% across both directions and three contrasts per direction.
1. First five minutes.
2. Full next 30 minutes.
3. Front-loading, first five minutes minus one fifth of returns in minutes 5–30. This compares equally long slices. A change here alone cannot establish a faster reaction without a detectable response. No inference about ordering inside the initial five minutes.

Secondary, unadjusted: cumulative 15 minutes, 5–15 and 15–30 increments, and same-window association controlling for SPY (omit current target). Check SOXX instead of SMH, US date cutoff, exclude first half hour (t ≥ 10:05), trim largest 1% absolute source returns in each regime, and a 2021-01-01 placebo on pre-break sessions. Treat any additional checks as exploratory. A null leaves room for small or sub-five-minute responses. These hours cannot resolve what happened before the US open.
