# Pre-registered specification

**Status: FROZEN · 2026-12-18 · approved by Ryan**

Any change to the main specification requires Ryan’s approval and an entry in `DECISIONS.md`.

## Question

Has copper's daily sensitivity to AI stocks risen since ChatGPT, relative to zinc, after controlling for macroeconomic and equity-market factors?

## Main equation

$$
r_{Cu,t} - r_{Zn,t} = \alpha + \beta A_t + \gamma (A_t \times Post_t) + \delta\, Post_t + \sum_k \left(\theta_k X_{k,t} + \phi_k X_{k,t} \times Post_t\right) + \varepsilon_t
$$

**Estimand:** γ, reported with a 95% confidence interval.

## Variables

| Symbol | Series | Source | Transformation | Status |
| --- | --- | --- | --- | --- |
| r_Cu | SHFE copper (CU) | SHFE downloads | same-contract close-to-close log return | prior-session open interest leader (D-001) |
| r_Zn | SHFE zinc (ZN) | SHFE downloads | same-contract close-to-close log return | prior-session open interest leader (D-001) |
| A | Semiconductor factor | FRED `NASDAQSOX` | log return, US-dated, mapped to SHFE day | fixed (D-002) |
| X₁ | S&P 500 | FRED `SP500` | log return, US-dated | fixed |
| X₂ | CSI 300 | AKShare `sh000300` | log return, Shanghai-dated | fixed |
| X₃ | Broad US dollar index | FRED `DTWEXBGS` | log return, US-dated | fixed |
| X₄ | 10-year Treasury yield | FRED `DGS10` | first difference (pp), US-dated | fixed |
| Post | ChatGPT break | — | 1 if SHFE date ≥ 2022-11-30 | fixed (D-005) |

## Sample

- Download from 2017-12-01. The estimation sample starts at the first SHFE trading day of January 2018 and ends at the last date common to all series at download time. Record the realized endpoint with the results.
- Exclude and log intervals affected by unexpected gaps or missing required futures closes (D-006).

## Timing

- For CU, ZN, AL and AU select the highest open interest contract as of the prior SHFE session. Use the selected contract’s own previous close on roll days.

- SHFE trading day *t* = night session from the preceding working day + day session to 15:00 Beijing. Use the close (收盘价), not settlement (结算价).
- US series on SHFE day *t* = the most recent US session that closed before 15:00 Beijing on *t*, using explicit timezone conversion.
- CSI 300 uses the same Shanghai date.
- If only one market is open, compound its returns into the next common trading day in either direction. Sum log returns and yield changes.

## Inference

- OLS with Newey–West HAC standard errors. Use floor(4·(T/100)^(2/9)) lags for each sample of T observations (D-003).
- Report coefficient, standard error, 95% CI, N, and sample dates.

## Pre-specified robustness checks

1. Test 2020-01-01 and 2021-01-01 separately using only SHFE dates before 2022-11-30 (D-004).
2. Replace the main cutoff with 2025-01-01 on the full sample (D-004). Each cutoff applies from the first eligible observation on or after that date.
3. Aluminium in place of zinc, and copper alone (no differencing).
4. Drop the largest 1% of days by |r_Cu − r_Zn|.
5. Use adjusted SMH log returns in place of NASDAQSOX.
6. Repeat the main CI with five HAC lags.
7. Shift the SHFE cutoff to 2022-12-01.

## Interpretation rule

Let γ̂ be the main estimate and [L, U] its 95% Newey–West confidence interval. A meaningful increase starts at γ = 0.05 (D-007), equivalent to an additional 5 basis points of copper-minus-zinc return per 1% semiconductor return, holding controls fixed.

For γ̂ > 0, flag either pre-ChatGPT placebo as comparable if its estimate is at least 0.75 × γ̂ (D-008). Report both placebo estimates and their 95% confidence intervals. The flag applies regardless of statistical significance.

- **Supports a meaningful rise** if γ̂ ≥ 0.05, L > 0 and neither placebo is comparable.
- **Challenges a meaningful rise** if U < 0.05.
- **Leaves open** in all other cases.

Report separately whether the main interval lies entirely above 0.05, entirely below it, or includes it. The regression measures semiconductor sensitivity and cannot isolate AI spending.
