# Decisions log

Each methodological choice gets an entry. Add new ones at the bottom with the next ID. Entries with Status `OPEN` must be resolved before `SPEC.md` is frozen.

Format:

```
## D-XXX · <short title>
Status: OPEN | DECIDED <date> · <agent> · Ryan approved: yes/no
Question:
Options:
Decision:
Reason:
```

---

## D-001 · Futures contract selection and roll rule
Status: DECIDED 2026-12-18 · Codex · Ryan approved: yes
Question: Which SHFE contract represents CU, ZN, AL and AU on each day, and when do we switch?
Options:
- Highest open interest each day (common "dominant contract" rule)
- Highest volume, with a persistence filter to avoid flip-flopping
- Fixed calendar roll (e.g. switch to the next active month N days before delivery)
Constraint: returns are always same-contract. On a roll day, use the new contract's own previous close.
Decision: For CU, ZN, AL and AU select the contract with highest prior-session open interest. Use its own previous close on rolls.
Reason: Prior-session positions avoid selecting on same-day activity and reduce sensitivity to volume spikes.

## D-002 · Primary semiconductor factor
Status: DECIDED 2026-12-18 · Codex · Ryan approved: yes
Question: Which series is A in the main regression?
Options:
- FRED `NASDAQSOX` (PHLX Semiconductor Index, price index; proposed primary on the Notion page)
- SMH or SOXX ETF via yfinance (total-return adjusted, so it includes dividends)
Decision: Use FRED NASDAQSOX as primary and adjusted SMH for robustness.
Reason: The price index matches the S&P 500 price-return convention. SMH tests alternative weights and includes dividends.

## D-003 · Newey–West lag length
Status: DECIDED 2026-12-18 · Codex · Ryan approved: yes
Options: rule of thumb floor(4·(T/100)^(2/9)) (7 for T = 2,000); fixed 5 (one trading week); report both.
Decision: Use floor(4·(T/100)^(2/9)) for each estimation sample of T observations. Also report the main 95% CI with five lags.
Reason: The rule scales with sample size. Five lags check sensitivity to bandwidth.

## D-004 · Robustness break dates
Status: DECIDED 2026-12-18 · Codex · Ryan approved: yes
Question: Which placebo dates before 2022, and which exact H1 2025 date for the second break?
Decision: Use 2020-01-01 and 2021-01-01 separately on SHFE dates before 2022-11-30 only. Use 2025-01-01 as an alternative break on the full sample. Start each indicator at the first eligible observation on or after its cutoff.
Reason: Calendar boundaries avoid selecting dates by fit. Restricting placebos excludes the actual post period. The 2025 split follows [Linköping Figure 8](https://www.diva-portal.org/smash/get/diva2:2085662/FULLTEXT01.pdf).

## D-005 · Post dummy calendar
Status: DECIDED 2026-12-18 · Codex · Ryan approved: yes
Question: ChatGPT launched on 30 Nov 2022 (US time). The US session of 30 Nov maps to SHFE trading day 1 Dec. Should Post = 1 start on SHFE date 2022-11-30 (as on the Notion page) or 2022-12-01 (the first SHFE day that contains post-launch US information)?
Decision: Start Post on SHFE 2022-11-30. Repeat with 2022-12-01.
Reason: Preserve the brief’s cutoff and check the first SHFE close following the US launch-day close.

## D-006 · Missing data and holiday handling
Status: DECIDED 2026-12-18 · Codex · Ryan approved: yes
Question: How do we treat days where a control is missing (e.g. FRED gaps) but both markets traded? Options: drop the day, or carry the series forward.
Decision: Compound scheduled closures in either market to the next common observation, summing log returns and yield changes. Exclude and log intervals affected by unexpected gaps or missing required futures closes.
Reason: Matched intervals preserve holiday moves. Forward-filling gaps would impose zero changes.

## D-007 · Economically meaningful increase
Status: DECIDED 2026-12-18 · Codex · Ryan approved: yes
Options: Judge direction alone or set a minimum economically meaningful increase.
Decision: Set the minimum at γ = 0.05. Apply the verdict rules in SPEC.md and report where the 95% interval falls relative to 0.05.
Reason: A 5% semiconductor move implies an additional 25 basis points of relative copper return at this threshold, a judgement-based benchmark for commodity risk.

## D-008 · Comparable placebo
Status: DECIDED 2026-12-18 · Codex · Ryan approved: yes
Options: Compare magnitudes alone or also require statistical significance.
Decision: For a positive main estimate, flag either placebo reaching at least 75% of that estimate in the same direction. Report both 95% intervals regardless of the flags.
Reason: A similar increase before ChatGPT weakens the timing interpretation. The 75% cutoff allows some variation, and the shorter placebo samples may have limited power.

## D-009 · Interval construction
Status: DECIDED 2026-12-22 · Claude · Ryan approved: yes
Question: Which critical values and small-sample treatment give the "95% Newey–West interval"?
Options: normal critical values with no correction; t critical values with T/(T−k) scaling.
Decision: Bartlett kernel, normal critical values (±1.96 standard errors), no small-sample correction.
Reason: Standard large-sample version. At about 2,000 observations the alternative widens intervals by about 0.4%.

## D-010 · Rounding for the largest 1% of days
Status: DECIDED 2026-12-22 · Claude · Ryan approved: yes
Question: How many observations does "drop the largest 1%" remove when 1% is not a whole number?
Options: round up; round down; round to nearest.
Decision: Round up: 21 of the current 2,069. Recompute the lag length on the smaller sample.
Reason: Removes at least 1%. Fixed before estimation.

## D-011 · Lags across excluded intervals
Status: DECIDED 2026-12-22 · Claude · Ryan approved: yes
Question: How do Newey–West lags treat observations on either side of an excluded or dropped interval?
Options: treat them as adjacent; count lags in calendar time.
Decision: Treat them as adjacent.
Reason: Few intervals are affected (18 excluded in the main sample), and it is the standard estimator on the retained rows.

These three were settled before any estimation on real data. They fill in details and do not change the main equation.

## D-012 · Blank dollar and Treasury values
Status: DECIDED 2026-12-22 · Claude · Ryan approved: yes (the merge and the exclusion; see the note on 2021-12-31)
Question: How does D-006 apply on the 27 dates when US stocks traded but DTWEXBGS, or both DTWEXBGS and DGS10, are blank?
Decision: Merge the 17 dates with both blank (Columbus and Veterans Day closures) into the next common observation. On the 10 dollar-only dates, exclude and log each interval that starts or ends on the gap.
Reason: The first group are scheduled closures and the second are unexpected gaps.
Note: Nine of the 10 gaps are interval endpoints, giving 18 exclusions. The tenth, 2021-12-31, falls inside the New Year interval ending SHFE 2022-01-04. Both endpoint values exist, so that interval is kept. Ryan was told that this gap excludes nothing but was not asked about it separately. Recorded before estimation.

## D-013 · Independent reviewer in place of Codex
Status: DECIDED 2026-12-22 · Claude · Ryan approved: yes
Question: Can estimation go ahead without a Codex review of the returns and alignment?
Decision: Yes. An independent Claude reviewer rebuilt both from the rules and raw data before reading the code. AGENTS.md section 7 now allows this.
Reason: Codex is not working today. The rebuild matched all 2,069 observations. Limitation: both are Claude, so a shared blind spot is possible.

---

The entries below belong to `docs/EXTENSION_SPEC.md`. They do not affect the main specification. All were settled before any extension estimate was computed.

## D-014 · Weekly and monthly periods
Status: DECIDED 2026-12-24 · Claude · Ryan approved: not asked individually
Question: Where does each period end, and what happens at the edges?
Options: calendar period ends; last complete session; overlapping windows.
Decision: End each ISO week or calendar month at its last session with every main series present. Sum daily same-contract returns between endpoints. Leave out a final week or month the sample does not reach the end of (the week of 21 December 2026 and December 2026).
Reason: No overlap, no use of later data, and gaps in the dollar index move an endpoint by a session instead of removing a whole period.

## D-015 · Periods that straddle 30 November 2022
Status: DECIDED 2026-12-24 · Claude · Ryan approved: not asked individually
Decision: Post = 1 only when every session in the period is on or after 30 November 2022. The week ending 2 December 2022 therefore counts as before; December 2022 is the first month after.
Reason: Reproduces the daily dummy exactly and keeps the after-period clean.

## D-016 · Separate folder for extension downloads
Status: DECIDED 2026-12-24 · Claude · Ryan approved: not asked individually
Decision: Save new raw files in `data/raw/extension/<date>/`, used only once marked COMPLETE. Do not refresh the original files.
Reason: The original analysis must keep reproducing from its own snapshot.

## D-017 · Choices the extension spec left open
Status: DECIDED 2026-12-24 · Claude · Ryan approved: not asked individually
Recorded after the runs, at the request of the methods review. None was changed after seeing results.
- Zinc fundamentals are tested in two sets: A (LME stocks, gas, oil; all 459 weeks) and B (A plus SHFE stocks; 445 weeks), because the SHFE series has gaps and switches definition.
- Chinese macro series enter as published levels or yearly rates. Months without a separate value-added figure are dropped, 18 in all.
- One blank CPI month is interpolated, for the deflated long-run checks only.
- Gregory-Hansen adds a common-trend version and London copper, both secondary.
- Henry Hub gas was downloaded but not used. European gas is the relevant energy cost for zinc smelters.
- "No value published after the close enters" refers to when prices are observed. FRED publishes oil and dollar values later.

## D-018 · Checks added after results
Status: DECIDED 2026-12-24 · Claude · Ryan approved: not asked individually
Decision: X1 to X3 were added on seeing the first results and X4 to X6 at the methods review's request. All are in `ext_exploratory.py`, labelled exploratory, and none enters the verdict.

## D-019 · What "one lead" means
Status: DECIDED 2026-12-24 · Claude, on Codex's review · Ryan approved: yes (asked for the fix)
Decision: For daily rows the lead is the return over the single US session after the mapped one. For weekly rows it is the next week.
Reason: The spec asks about a US session that has not happened yet. The next retained row differed from it in 77 of 2,063 cases, after holidays and exclusions. This changes a secondary and an exploratory check only.

## D-020 · Exploratory zinc decomposition (X7)
Status: DECIDED 2026-12-24 · Claude · Ryan approved: yes (asked for the yuan test and the section)
Decision: Split Shanghai zinc's daily return into the yuan (FRED DEXCHUS), London three-month zinc and a residual Shanghai premium, using the same regression for each part. Report the change with and without the 2021-22 energy crisis: main window 2021-09-01 to 2022-12-31, plus variants ending 2022-11-29 and covering 2021-10-01 to 2022-09-30. Store DEXCHUS in `data/raw/extension_fx/<date>/`.
Alternatives: Add the yuan to the 24 December snapshot (rejected, because Codex had checked that snapshot file by file). Choose the crisis window from zinc's own moves (rejected, because it would select on the outcome). Use LME cash prices (three-month is closer to SHFE's traded contracts).
Reason: Ryan asked why zinc's sensitivity rose. The window and the decomposition were chosen after seeing results, so everything here is exploratory and labelled that way in the report.

## T-001 · Codex · 2026-12-24 · Intraday follow-up
Ryan requested the research question. The detailed choices were made by Codex and were not individually approved. The main and extension specifications remain unchanged.
Decision: Freeze docs/TRANSMISSION_SPEC.md before estimation (e93e3bb). Use actual prior-OI CU contracts during common trading hours and SMH with SPY controls, with six Holm-adjusted changes and session-level HAC. SOXX is a check. CPER was screened but trades too sparsely for this purpose. The free contract archive sets the June 2025 endpoint. This gives direct five-minute comparisons without a synthetic continuous roll or a daylight-saving change to the US window.
Additional checks: Omit sessions with inconsistent copper volume as an exploratory check. After the main timing tests, specify docs/TRANSMISSION_CLOCK.md (7d0b9ac) to distinguish the overlapping overnight return from subsequent US trading. Retain SMH's already split-adjusted May 2023 observations. Treat all clock decomposition findings as exploratory.

## T-002 · Codex · 2026-12-24 · London timing comparison
Ryan requested London as a comparison. Detailed choices were not individually approved. Use the archived Westmetall three-month official quote, with cash as a check, matched to Shanghai close-to-close moves and the later US trading day. Daily observations cannot recover London intraday speed. The design in docs/LME_TIMING_SPEC.md was recorded before estimation. A joint model with both venues was added after seeing the separate estimates. All results are exploratory.
