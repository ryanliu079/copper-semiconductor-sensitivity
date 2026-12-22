# AGENTS.md: Has AI Changed the Pricing Dynamics of Copper Futures?

This file is the shared brief for every coding agent on this project (Codex reads it directly, and Claude Code loads it through `CLAUDE.md`). Edit project rules **here**, not in `CLAUDE.md`, so the two agents never drift apart.

Source of truth for the research design: Ryan's Notion page "Has AI Changed the Pricing Dynamics of Copper Futures?" (under ICBC Dalian Internship: Log & Project). If this file and the Notion page disagree, flag it to Ryan. Don't silently pick one.

---

## 1. Research question

> **Has copper's daily sensitivity to AI stocks risen since ChatGPT, relative to zinc, after controlling for macroeconomic and equity-market factors?**

- Independent research, planned for **21–25 Dec 2026**, about 13 hours in total. Public data only.
- Semiconductor returns **proxy** for AI sentiment, but they also reflect chip cycles, consumer demand and export controls. The regression **cannot isolate AI spending**. Never write it up as if it does.
- The expected effect is **small**. The 2026 Linköping thesis attributes about 3.5% of the ten-day-ahead forecast-error variance of London copper futures returns to shocks in a portfolio of AI-related stocks. Its sample starts in November 2022, so it cannot show a change since ChatGPT. **No change is a valid result.**

## 2. Main specification (pre-registered)

$$
r_{Cu,t} - r_{Zn,t} = \alpha + \beta A_t + \gamma (A_t \times Post_t) + \delta\, Post_t + \sum_k \left(\theta_k X_{k,t} + \phi_k X_{k,t} \times Post_t\right) + \varepsilon_t
$$

| Term | Definition |
| --- | --- |
| $\gamma$ | **The answer.** Change in copper's semiconductor sensitivity after ChatGPT, relative to zinc |
| $A_t$ | Semiconductor factor: daily log return of PHLX Semiconductor Index (FRED `NASDAQSOX`, proposed primary) or SMH/SOXX (robustness). **Primary series must be fixed in `docs/DECISIONS.md` before any estimation.** |
| $Post_t$ | 1 from **2022-11-30** onwards, 0 before |
| $X_{k,t}$ | Controls: S&P 500 return (FRED `SP500`), CSI 300 return (`sh000300`), broad USD index return (FRED `DTWEXBGS`), **change** in 10-year Treasury yield (FRED `DGS10`). Every control is also interacted with $Post$, so a shift in macro sensitivity is not mistaken for an AI effect. |
| Sample | January 2018 to latest available (download from 2017-12-01 so the first January 2018 return exists) |
| Errors | Newey–West HAC. Record the lag choice in `docs/DECISIONS.md`. |
| Reporting | Point estimate **with confidence interval**, not just a p-value |

**Pre-registration rule:** `docs/SPEC.md` holds the exact specification and must be written and committed (or dated in `docs/HANDOFF.md`) **before** anyone looks at $\gamma$. After that, any change to the main spec needs Ryan's sign-off and an entry in `docs/DECISIONS.md` explaining why. Exploratory variants go under robustness, clearly labelled.

### Why zinc
Zinc shares much of copper's exposure to China and the global cycle, with a weaker AI story. Differencing removes the common metals/China factor.

## 3. Data construction rules

These are the most error-prone parts of the project. Get them right before running regressions.

### Futures returns (SHFE CU, ZN, AL, AU)
- **Same-contract close-to-close log returns:** $r_t = \ln(C_t / C_{t-1})$, where both closes come from the same contract. On a roll day, use the newly selected contract's **own** previous close. Never compute a return across two different contracts.
- Use **收盘价 (close, last trade)**, not **结算价 (settlement, the day's volume-weighted average price)**. Settlement blends trades before and after overnight news.
- The contract-selection (roll) rule is an **open decision**. Write it in `docs/DECISIONS.md` before building the series. (The DCE agricultural project used a different volume-leader rule; don't copy it without Ryan agreeing.)
- Primary source: SHFE historical downloads (daily close, volume, open interest by contract). AKShare is a cross-check only.

### Calendar alignment
- An SHFE trading day *t* = night session (21:00–01:00 Beijing, starting the **preceding** working day) + day session ending **15:00 Beijing** on *t*.
- **Match each SHFE close with the last US session that closed before it.** In practice this is the most recent US trading date strictly before the SHFE date (the US close at 16:00 ET is 04:00/05:00 Beijing the next calendar day). Implement this with explicit timezone conversion (`America/New_York` → `Asia/Shanghai`), handle DST, and **unit-test it**. Don't hard-code an offset.
- **CSI 300** uses the same Shanghai date as SHFE (contemporaneous, both close 15:00 Beijing).
- **Holidays:** when only one market is open, **compound** the open market's returns into the next day both are open (e.g. US returns during China's Golden Week roll into the first SHFE day after it).
- FRED US series (`SP500`, `NASDAQSOX`, `DTWEXBGS`, `DGS10`) are US-dated and follow the US alignment rule. `DGS10` enters as a first difference in percentage points, not a log return.
- FRED uses `.` for missing values. Read with `na_values="."`.

### Raw-data discipline
- Save every download **unchanged** to `data/raw/` with the source and download date in the filename (e.g. `data/raw/fred_SP500_2026-12-21.csv`). Never edit raw files by hand.
- Log every download in `data/raw/MANIFEST.md`: source URL, date, row count, first/last date, duplicate count.
- Check the reference closes from the Notion page as a sanity check: `NASDAQSOX` 2018-01-02 = 1,287.70; `SP500` 2018-01-02 = 2,695.81.
- yfinance ETFs: use adjusted closes, check split dates, and document the dividend adjustment when comparing ETFs with price indices.

## 4. Deliverables

1. **Main regression**: $\gamma$ with CI, full coefficient table.
2. **Rolling 252-session sensitivity chart** (copper-minus-zinc on $A$).
3. **Robustness checks**
   - Placebo (fake) break dates before 2022. A similar $\gamma$ there undermines the result.
   - Second break date in H1 2025 (where the Linköping thesis reports a structural break).
   - Aluminium instead of zinc, and copper alone (no differencing).
   - Drop the largest 1% of days.
4. **Case studies** (descriptive only): DeepSeek sell-off (Jan 2025), Alphabet guidance (Feb 2025, $75bn vs $58.84bn expected), Meta guidance (30 Jul 2025, contaminated by the US copper tariff news that day), AI sell-off (Nov 2026). For each, record the Shanghai time, what was expected, copper and zinc moves, and any other major news. **Every case study needs a cited source.** Measure surprises against market expectations, not just prior guidance.
5. **Effect-size table**: $\Delta P/P \approx (\Delta D_{AI}/Q)/(\epsilon_s+\epsilon_d)$. Baseline: $10bn, $40m/MW, 35 t/MW, Q = 28 Mt, elasticities summing to 0.5, giving about 0.06%. Vary cost per MW, copper intensity and elasticities.
6. **Copper–gold chart**: 60- and 252-session rolling correlations. Background only, not a test of AI. Note that both are yuan-priced, so FX pushes them together.
7. **Two-page report with three charts** stating whether the evidence **supports, challenges, or leaves open** a rise in AI sensitivity.

**If time runs short:** drop case studies before robustness checks.

**Done when:** the full analysis reruns from `data/raw/` with one command, every case study has a source, and the report gives a clear verdict.

**Parked (do not build unless Ryan asks):** inventory (仓单) interaction, full CapEx event study, 2030 equilibrium scenarios.

## 5. Repository layout

```
AGENTS.md            shared rules for all agents (this file)
CLAUDE.md            Claude Code entry point, imports this file
docs/
  SPEC.md            frozen pre-registered specification
  DECISIONS.md       dated log of every methodological choice and why
  HANDOFF.md         running log between agents (see §7)
data/
  raw/               untouched downloads + MANIFEST.md   (gitignored except MANIFEST)
  interim/           cleaned per-source series
  processed/         aligned analysis panel
src/copper_ai/       importable package: download, clean, align, model, plots
scripts/             thin entry points (e.g. run_all.py)
tests/               pytest, especially calendar alignment and roll logic
notebooks/           exploration only, never the source of a reported number
outputs/figures/     charts used in the report
outputs/tables/      regression and effect-size tables
reports/             the two-page write-up
```

## 6. Coding conventions

- Python 3.11+. Core libraries: `pandas`, `numpy`, `statsmodels` (OLS with `cov_type="HAC"`), `matplotlib`, `yfinance`, `akshare`. Pin versions in `requirements.txt`.
- Logic lives in `src/copper_ai/`, not notebooks. Every reported number must come from code that reruns from raw data.
- Functions take and return `pandas` objects indexed by a `DatetimeIndex`. Name columns explicitly (`cu_ret`, `zn_ret`, `semi_ret`, `post`, …).
- Write tests for: return construction across rolls, US→SHFE date mapping (including DST changes and Golden Week / Chinese New Year), holiday compounding, and the Post dummy.
- Set random seeds for anything stochastic. Use no network calls outside `download` modules.
- Charts: label axes with units, mark 2022-11-30 with a vertical line, save as PNG and SVG to `outputs/figures/`.
- The Notion page's Python starter is **untested**. Treat it as a sketch.

## 7. Collaboration protocol (Claude Code ↔ Codex)

Two agents work in this folder. Ryan assigns tasks and has the final say.

1. **Read `docs/HANDOFF.md` first** at the start of every session to see what the other agent did and what is in flight.
2. **One writer per file at a time.** If a task touches a file the other agent is listed as working on, stop and ask Ryan.
3. **Append a HANDOFF entry when you finish**, newest at the top:
   ```
   ## 2026-12-21 · Codex · Download FRED + ETF series
   Done: …
   Files changed: …
   Checks run: … (tests, row counts, sanity closes)
   Open questions / for review: …
   Next: …
   ```
4. **Methodological choices go in `docs/DECISIONS.md`**, not buried in code comments. Format: date, agent, decision, alternatives considered, reason, whether Ryan approved.
5. **Cross-review:** when one agent builds a data-construction step (returns, rolls, calendar alignment), the other reviews it before it feeds a regression. If the other agent is not working that day, an independent reviewer agent may stand in: it must rebuild the step from the rules and raw data before reading the code, and compare every value. Note the review, and who did it, in HANDOFF.
6. **Don't rewrite the other agent's work silently.** If you think something is wrong, say so in HANDOFF (or fix it and say exactly what and why).
7. If the folder is a git repo, make small commits and prefix messages with the agent: `[codex] …` / `[claude] …`.

## 8. Guardrails

- **Never fabricate data, prices, dates or citations.** If a download fails or a number can't be verified, say so and leave a `TODO`.
- Don't look at or report $\gamma$ before `docs/SPEC.md` is frozen.
- Don't overstate. The design measures sensitivity to **semiconductor stocks**, not AI capex.
- Don't add complexity the plan has parked. Stay within the 13-hour budget and flag scope creep.
- Ask Ryan before any spec change, adding new data sources that need accounts or payment, or deleting anything in `data/raw/`.
