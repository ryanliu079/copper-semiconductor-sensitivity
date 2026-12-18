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
