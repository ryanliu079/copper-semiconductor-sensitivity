# Did copper or semiconductor stocks start moving first?

**No clear change in either direction during overlapping hours.** A five-minute move in Shanghai copper did not reliably predict a stronger subsequent move in US semiconductor equities after ChatGPT. The reverse test also found no reliable change. Neither market showed a measurable shift toward faster responses. This leaves open reactions inside five minutes and news absorbed before US trading.

The most suggestive estimate actually points toward a **weaker** response. Before the break, a 1% move in the semiconductor fund SMH was associated with a 3.4 basis point move in copper over the next half hour. After the break that estimate was 0.9 basis points. The difference was −2.5 basis points, with a 95% interval from −5.9 to +0.9. The data constrain a rise more tightly in this direction than in the reverse direction.

![Change in the next 5, 15 and 30 minutes](../outputs/figures/timing_response.png)

## What the clock shows

The study uses 37,646 observations across 1,642 joint trading days from January 2018 through June 2025. A signal is a five-minute log return ending between 09:40 and 11:30 New York time, when Shanghai copper futures are trading at night. Each comparison accounts for the target's own five-minute move, the S&P 500 ETF (SPY) move and the time of day. Those relationships can all change on the SHFE trading date of 30 November 2022.

The table gives basis points of response per 1% source move, a unit of measurement rather than a typical five-minute shock. The speed test compares the first five minutes with the average five minutes over the following 25. A positive change would mean more response early relative to later, assuming a positive response.

| Earlier move → later response | Window | Before | After | Change (95% interval) | Holm p |
|---|---|---:|---:|---:|---:|
| Copper → SMH | 5 min | 1.7 | −1.5 | −3.1 [−9.6, 3.4] | 1.00 |
| Copper → SMH | 30 min | −2.5 | 4.6 | 7.1 [−6.5, 20.7] | 1.00 |
| Copper → SMH | Speed test | 2.5 | −2.7 | −5.2 [−13.2, 2.8] | 1.00 |
| SMH → copper | 5 min | 0.7 | 0.6 | −0.1 [−1.5, 1.3] | 1.00 |
| SMH → copper | 30 min | 3.4 | 0.9 | −2.5 [−5.9, 0.9] | 0.85 |
| SMH → copper | Speed test | 0.2 | 0.6 | 0.4 [−1.0, 1.9] | 1.00 |

The [six tests](../docs/TRANSMISSION_SPEC.md) were fixed before estimation on a period already used in earlier research. Intervals are pointwise. Holm adjusts the six p-values together. Overlapping returns share observations, so uncertainty uses Newey–West on daily sums of regression scores. There were 1,061 days before and 581 after. Treating every bar as an independent observation would overstate precision.

**Sensitivity checks.** Replacing SMH with SOXX, using the US cutoff date, and dropping the opening half hour leave the six changes individually inconclusive. Trimming the largest 1% of source moves gives a decline of 3.5 basis points in the 30-minute copper response (unadjusted p = 0.025). Dropping the opening half hour reduces the estimated decline to 0.7 basis points (p = 0.753). The trimmed result is one of many secondary comparisons. The 2021 placebo also shows a change in same-window association, a warning against attributing fluctuations to ChatGPT.

## Why the earlier daily result can coexist with this one

The US close-to-close return called “next session” starts while it is still early morning in China. It includes Shanghai's trading day. News that reaches both markets during that time could produce a daily association even if neither predicts the other once both trade.

An [exploratory check](../docs/TRANSMISSION_CLOCK.md) uses 1,336 dates and isolates copper's 09:05–15:00 Beijing return. With identical controls, a 1% copper move was associated with the following *changes* in SMH sensitivity after the break.

| US measurement window | Change in basis points (95% interval) |
|---|---:|
| Previous close through 09:35 ET, overlapping Shanghai | +9.9 [−7.7, 27.4] |
| 09:35 ET through US close, strictly later | −3.5 [−22.0, 15.0] |
| Combined close to close | +6.3 [−21.4, 34.1] |

Only the overlapping window has a positive contribution to the point estimate. The uncertainty is too wide to locate the change reliably. In the reverse test, a 1% late US semiconductor move was associated with a change of +4.3 basis points in the following Shanghai daytime return [−9.9, 18.6]. These are descriptive checks. They use different windows, controls and instruments from the earlier X4 regression and cannot identify the origin of news. No result here identifies AI spending.

## Data and reproducibility

- [Five-minute Shanghai contract files](https://github.com/Freddy-Hexas/china-futures-5min-2015-2025) were matched to the official prior-session open-interest leader. Friday nights map to the next SHFE session. All 1,816 selected 15:00 closes match official records. Volume differs on 21 dates, 18 in the main panel. Excluding them leaves the verdict unchanged.
- [Syncster minute bars](https://huggingface.co/datasets/syncster-data/historical-market-data) were converted from UTC with US daylight saving. The study uses actual positive-volume endpoint closes throughout. Corporate action factors cancel inside a session. SMH is continuous across the May 2023 split. SOXX differs from the later Yahoo snapshot by a constant scale of approximately three. After normalizing scales, last US trades differ from Yahoo closes by over 10 basis points on 87 of 1,883 SMH dates and 156 SOXX dates. These checks cannot certify every trade timestamp. The exploratory overnight calculation uses price returns without dividend reinvestment.
- From the archived files in this worktree run `.venv/bin/python scripts/run_transmission.py`. A fresh environment needs `requirements.lock.txt` and `requirements-transmission.txt`. The [manifest](../data/raw/MANIFEST.md) records source URLs and hashes. The tables and chart are generated, and this dated interpretation is static.

[Primary and sensitivity estimates](../outputs/tables/timing_results.csv) · [Clock decomposition](../outputs/tables/timing_clock.csv) · [Session checks](../outputs/tables/timing_sessions.csv) · [ETF checks](../outputs/tables/timing_etf_checks.csv)
