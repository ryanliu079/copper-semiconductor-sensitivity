# Exploratory plan: was it copper or zinc, and when?

Written 2026-12-22, after the main result was known and before any of the tests below were run. Ryan approved the two questions. Everything here is exploratory. The main specification and its verdict do not change.

Same observations, controls, interactions and Newey–West errors as SPEC.md. Only the left-hand side (E1) or the break date (E2) changes.

## E1 · Metals basket
Metals: aluminium (al), zinc (zn), lead (pb), nickel (ni), tin (sn), all SHFE, with the D-001 contract rule. A basket is the equal-weighted mean of the metals' log returns. An interval with a missing return for a metal is dropped only from tests that use that metal, and the count is reported.

Key tests (γ at 2022-11-30):
1. copper − five-metal basket
2. copper − basket without zinc (al, pb, ni, sn)
3. zinc − the same four-metal basket

Tests 2 and 3 split the main result exactly: γ(cu − zn) = γ(cu − basket4) − γ(zn − basket4) on a common sample.

Reading: "mostly a zinc story" if test 2's 95% interval includes zero and test 3's does not. "Copper also fell" if test 2's interval is below zero. Otherwise unclear.

Descriptive only: baskets leaving out each metal in turn, and each metal alone.

## E2 · Unknown break date
For every candidate date in the middle 70% of the sample, fit the main equation with the break at that date (all interactions included) and compute the HAC Wald statistic for γ = 0. Take the largest (sup-Wald). The p-value comes from a fixed-regressor wild bootstrap (Rademacher weights, 999 draws, seed 20261222) under no break in any coefficient.

Key series: copper − zinc. Descriptive: copper alone, zinc alone, copper − five-metal basket.

Reading: the timing fits ChatGPT if p < 0.05 and the best date is within 63 observations of 2022-11-30. If p < 0.05 and the best date is further away, the timing does not favour ChatGPT. If p ≥ 0.05, there is no clear single break in semiconductor sensitivity.

Known limits: several tests are run, so some may look significant by chance. The bootstrap assumes little autocorrelation in the errors. A single break cannot describe a rise and later fall.

## E3 · US-traded copper (CPER)
Added 2026-12-22, after E1 and E2 were run and before any CPER data were downloaded. Ryan approved the download and test.

Question: does copper's sensitivity to semiconductors change when both close at 16:00 New York on the same day?

- Series: CPER (United States Copper Index Fund), Yahoo Finance, adjusted close, saved unchanged in `data/raw/` and logged in the manifest. The fund handles futures rolls itself.
- Calendar: US sessions. CPER, `NASDAQSOX`, `SP500`, `DTWEXBGS` and `DGS10` share the US date. CSI 300 uses the latest Shanghai close before the US close on that date.
- Merging mirrors D-006 and D-012: a US session is an observation unless there has been no new CSI 300 close since the last one, or the dollar and Treasury yield are both blank. Those sessions merge forward. Intervals starting or ending on a dollar-only gap are excluded and logged.
- Sample: first US session of January 2018 to the last date common to all series. Post = 1 from US date 2022-11-30.
- Equation: the main equation with CPER's log return alone on the left. Same controls, interactions and Newey–West rule. There is no zinc comparison.

Key test: γ on the full sample. Reading: "sensitivity rose" if the 95% interval is above zero, "fell" if below zero, "no clear change" if it includes zero. Also report where the interval sits relative to 0.05.

Check: repeat without intervals ending from 2025-02-25 to 2025-08-01, the period of US copper tariff news.

Descriptive only: placebo breaks at 2020-01-01 and 2021-01-01 on data before 2022-11-30; the largest 1% of |CPER| days dropped; SMH as the factor.

Data checks before estimation: session dates against SP500, duplicates, splits, zero-volume and zero-return days, extreme moves. If more than 2% of sessions have zero volume, report the test as unreliable.

Limits: copper alone lacks a metals comparison, so shared metals or China news is only partly controlled. US prices include tariff effects from 2025.
