# Extension specification: longer horizons, Nasdaq, long-run links and zinc

**Status: FROZEN 2026-12-24, before any estimate below was computed.** Requested by Ryan. Ryan set the questions; the detailed choices are Claude's and were not individually approved. `docs/SPEC.md`, its results and its verdict do not change.

**What was already known.** The daily results in `outputs/tables/` (copper − zinc −0.100; copper alone +0.011; zinc alone +0.111; copper − four metals −0.011; zinc − four metals +0.089; break date; CPER) were seen before this was written. All tests use the same calendar period. So "primary" below means *chosen and written down before estimation*, not confirmed on fresh data. Only data availability (row counts, first and last dates) was checked beforehand.

## Labels
- **Primary**: the tests listed in families F1 to F5. Multiplicity-adjusted.
- **Secondary**: planned here, unadjusted, used to interpret the primary tests.
- **Exploratory**: anything added after results are seen. Must be labelled so in tables and text.

## Common rules
- **Sample.** The existing panel, SHFE 2018-01-02 to 2026-12-21. New daily series are matched to the same nodes. The original data are not refreshed.
- **Timing.** US-listed series (indices, ETFs, WTI, Henry Hub) take the US session already mapped to each SHFE date. European gas (TTF) and LME stocks use the latest value dated strictly before the SHFE date. Chinese indices use the SHFE date. No value published after the SHFE close enters, except SHFE weekly stocks and monthly macro data, which describe the same period and are never read as predictors.
- **Break.** Post = 1 when every session in the interval falls on or after 2022-11-30. This reproduces the existing daily dummy.
- **Dependent variables.** Copper alone (`cu`) and copper minus the equal-weighted aluminium, lead, nickel and tin mean (`cu - basket4`) are primary, because zinc's own sensitivity moved. `cu - zn`, `cu - al` and `cu - basket5` are secondary.
- **Equation.** The SPEC equation, all controls interacted with Post.
- **Daily inference.** As SPEC: Bartlett HAC, floor(4(T/100)^(2/9)) lags, normal critical values.
- **Weekly and monthly inference.** Same kernel and lag rule, variance scaled by T/(T−k), t(T−k) critical values. Check: null-imposed wild bootstrap-t p-value (Rademacher, 9,999 draws, seed 20261224).
- **Power.** Minimum detectable change = 2.8 × SE. Also approximate power to detect true changes of 0.05 and 0.10. Power at the observed estimate is not reported, because it only restates the p-value.
- **Multiplicity.** Holm within each family. Benjamini–Hochberg across all primary tests as a second view.
- **Reading a γ.** *Rise*: estimate ≥ 0.05 and Holm p < 0.05. *Meaningful rise challenged*: upper 95% limit < 0.05. Otherwise *left open*. The 0.05 threshold (D-007) is used at every horizon.
- Association only. No result is described as an effect of AI, AI spending or copper demand.

## F1 · Does sensitivity change at longer horizons? (4 primary tests)
Weekly and monthly non-overlapping log returns. Each period ends at its last SHFE session with every series present; daily same-contract returns are summed between endpoints; a period with no such session merges into the next.

Primary: γ for `cu` and `cu - basket4`, weekly and monthly.

Secondary: the other dependents; pre and post slopes; placebos at 2020-01-01 and 2021-01-01 on pre-break data; a gross model without the S&P 500; monthly model with only the semiconductor term and S&P 500 interacted (fewer parameters); weekly periods ending Wednesday instead of the last session.

*Does the link strengthen with horizon?* γ_weekly − γ_daily and γ_monthly − γ_daily, and the same for post slopes, with 95% percentile intervals from a bootstrap of 3-month blocks drawn separately before and after the break, the three frequencies resampled together (1,999 draws).

## F2 · Semiconductors, technology or the whole market? (6 primary tests, daily)
For `cu` and `cu - basket4`:
1. N1: Nasdaq-100 replaces semiconductors, S&P 500 kept. Test γ_NDX.
2. N2: semiconductors, Nasdaq-100 and S&P 500 together, all interacted. Test γ_NDX and γ_SOX.

Secondary: Nasdaq Composite in place of Nasdaq-100; weekly versions; gross exposure to each index without other equity indices; rolling 252-observation correlations and sensitivities.

Multicollinearity: pairwise correlations, variance inflation factors and condition numbers before and after the break. If a VIF exceeds 10, the separate coefficients are described as weakly identified. The joint Wald test that all three equity interactions are zero is reported because it does not depend on separating them.

## F3 · Delayed transmission (4 primary tests)
Add lags of semiconductor and S&P 500 returns, both interacted: 5 daily, 4 weekly. Test the cumulative change Σγ_j including lag 0, for `cu` and `cu - basket4`.

Secondary: joint Wald test of the lagged semiconductor interactions; each lag; cumulative post slope; one lead of semiconductors as a check (Shanghai should not respond to a US session that has not happened, so a non-zero lead would point to common news or reverse influence). Lags count retained rows (D-011). Lag length is not chosen by fit.

## F4 · Long-run relationship (2 primary tests)
Monthly averages, May 1994 to November 2026: IMF copper price (USD, FRED `PCOPPUSDM`) against the semiconductor index and the Nasdaq Composite, in logs.

1. Order of integration: ADF (AIC lags) and KPSS, levels and differences, with constant and with trend. Zivot–Andrews on levels. A pair is tested only if both series look I(1): ADF does not reject in levels (5%, constant and trend) and rejects in differences.
2. **Primary:** Engle–Granger with constant and trend, copper on each index. The trend matters: without it, shared upward drift can look like a relationship.
3. Secondary: Engle–Granger without trend and with the direction reversed; Johansen trace (BIC lags); CPI-deflated prices; the 2018–2026 period weekly; zinc and aluminium as comparison metals; error-correction speed where cointegration is found.
4. Spurious correlation benchmark: share of 5,000 pairs of independent random walks, with each series' own drift and resampled own shocks, whose level correlation is at least as large as observed. Growth-rate correlations beside level correlations.
5. Breaks without assuming ChatGPT: Gregory–Hansen (level shift, and slope shift) with p-values simulated under no cointegration; the existing sup-Wald search applied to weekly `cu` and `cu - basket4` and to daily Nasdaq-100 sensitivity; global multiple-break search (0 to 3 breaks, at least 15% of the sample each, BIC) on the weekly copper equation. ChatGPT is favoured only if the best date is within 63 daily or 13 weekly observations of it and p < 0.05.

A long-run relationship is claimed only if Holm p < 0.05 for the primary test. The 2018–2026 window is short for cointegration, and a non-rejection there is weak evidence.

## F5 · Why did zinc change, and is it a fair control? (5 primary tests, daily)
Dependent: zinc alone.
1. Factor replaced by XLI (industrials), PAVE (infrastructure) and XLB (materials), S&P 500 kept: γ of each (3 tests).
2. Semiconductors with XLI, PAVE and XLB added, all interacted: γ_SOX. Does the semiconductor change survive? (1 test)
3. CSI infrastructure engineering index (`399995`) added to the main equation: its γ (1 test).

Secondary: IYT, RSP, XME; Chinese property (`399393`) and manufacturing (`399233`) indices if available; the same factors for copper.

*Fundamentals, weekly, zinc and zinc − basket4:* does γ_SOX shrink when changes in log LME zinc stocks, log SHFE zinc stocks, and log TTF gas and WTI are added, each interacted with Post? Same sample with and without. Does sensitivity differ when LME stocks are below their sample median (semiconductor × low-stock)? *Monthly:* Chinese manufacturing PMI, industrial value added and PPI, before and after, and the same comparison. Treatment charges are only public as annual benchmarks: tabulated with sources, not regressed. If a series is unavailable, say so.

*Is zinc a fair control?* For zinc, aluminium, lead, nickel, tin and basket4: (a) pre-break correlation with copper; (b) its own γ, whose interval should include zero; (c) Wald test that none of its slopes changed. A control is **suitable** if (b) and (c) both show no change at 5% and its pre-break correlation is at least zinc's minus 0.10. Copper is then retested against aluminium, basket4 and basket5 at every horizon.

## Overall verdict
On whether copper's pricing changed over longer horizons:
- **Supported** if at least one F1 test reads *rise* and the matching placebos are not comparable (D-008).
- **Challenged** if all four F1 tests read *challenged*.
- **Left open** otherwise, stating the smallest change that could have been detected.

F2 to F4 qualify this but cannot turn it into *supported*.

## Review
An agent that did not write the code rebuilds the weekly and monthly panels from raw data and these rules before reading the implementation, and re-estimates the primary tests in separate code. Differences are resolved before the report is final.
