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
Status: OPEN
Question: Which SHFE contract represents CU, ZN, AL and AU on each day, and when do we switch?
Options:
- Highest open interest each day (common "dominant contract" rule)
- Highest volume, with a persistence filter to avoid flip-flopping
- Fixed calendar roll (e.g. switch to the next active month N days before delivery)
Constraint: returns are always same-contract. On a roll day, use the new contract's own previous close.
Decision:
Reason:

## D-002 · Primary semiconductor factor
Status: OPEN
Question: Which series is A in the main regression?
Options:
- FRED `NASDAQSOX` (PHLX Semiconductor Index, price index; proposed primary on the Notion page)
- SMH or SOXX ETF via yfinance (total-return adjusted, so it includes dividends)
Decision:
Reason:

## D-003 · Newey–West lag length
Status: OPEN
Options: rule of thumb floor(4·(T/100)^(2/9)) (about 8 for T ≈ 2,000); fixed 5 (one trading week); report both.
Decision:
Reason:

## D-004 · Robustness break dates
Status: OPEN
Question: Which placebo dates before 2022, and which exact H1 2025 date for the second break?
Decision:
Reason:

## D-005 · Post dummy calendar
Status: OPEN
Question: ChatGPT launched on 30 Nov 2022 (US time). The US session of 30 Nov maps to SHFE trading day 1 Dec. Should Post = 1 start on SHFE date 2022-11-30 (as on the Notion page) or 2022-12-01 (the first SHFE day that contains post-launch US information)?
Decision:
Reason:

## D-006 · Missing data and holiday handling
Status: OPEN
Question: How do we treat days where a control is missing (e.g. FRED gaps) but both markets traded? Options: drop the day, or carry the series forward.
Decision:
Reason:
