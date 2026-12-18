# Pre-registered specification

**Status: DRAFT, not frozen.** Freeze it before anyone estimates or looks at γ. To freeze, fill in every `TBD`, get Ryan's sign-off, set the status line to `FROZEN · <date> · approved by Ryan`, and log it in `HANDOFF.md`. After freezing, changes go through `DECISIONS.md` with Ryan's approval.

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
| r_Cu | SHFE copper (CU) | SHFE downloads | same-contract close-to-close log return | roll rule TBD (D-001) |
| r_Zn | SHFE zinc (ZN) | SHFE downloads | same-contract close-to-close log return | roll rule TBD (D-001) |
| A | Semiconductor factor | TBD: FRED `NASDAQSOX` (proposed) or SMH | log return, US-dated, mapped to SHFE day | TBD (D-002) |
| X₁ | S&P 500 | FRED `SP500` | log return, US-dated | fixed |
| X₂ | CSI 300 | AKShare `sh000300` | log return, Shanghai-dated | fixed |
| X₃ | Broad US dollar index | FRED `DTWEXBGS` | log return, US-dated | fixed |
| X₄ | 10-year Treasury yield | FRED `DGS10` | first difference (pp), US-dated | fixed |
| Post | ChatGPT break | — | 1 if SHFE date ≥ 2022-11-30 | calendar TBD (D-005) |

## Sample

- Download from 2017-12-01. The estimation sample starts at the first SHFE trading day of January 2018 and ends at the last date common to all series at download time: TBD.
- Missing-data rule: TBD (D-006).

## Timing

- SHFE trading day *t* = night session from the preceding working day + day session to 15:00 Beijing. Use the close (收盘价), not settlement (结算价).
- US series on SHFE day *t* = the most recent US session that closed before 15:00 Beijing on *t*, using explicit timezone conversion.
- CSI 300 uses the same Shanghai date.
- If only one market is open, compound its returns into the next common trading day.

## Inference

- OLS with Newey–West HAC standard errors. Lags: TBD (D-003).
- Report coefficient, standard error, 95% CI, N, and sample dates.

## Pre-specified robustness checks

1. Placebo break dates before 2022: TBD dates (D-004).
2. Second break in H1 2025: TBD exact date (D-004).
3. Aluminium in place of zinc, and copper alone (no differencing).
4. Drop the largest 1% of days by |r_Cu − r_Zn|.
5. Alternative semiconductor factor (whichever of NASDAQSOX/SMH is not primary).

## Interpretation rule

- **Supports a rise:** γ > 0 and the 95% CI excludes 0, and placebo breaks don't produce comparable γ.
- **Challenges a rise:** the CI is centred near 0 and tight enough to rule out economically meaningful increases, or γ < 0.
- **Leaves open:** anything else.
- The factor measures sensitivity to semiconductor stocks, not AI spending.
