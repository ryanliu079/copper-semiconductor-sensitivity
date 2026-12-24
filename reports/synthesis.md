# Did the AI boom change what moves copper prices?

**We found no clear sign that copper started following chip stocks more closely after ChatGPT came out.** We checked what happened when chip stocks went up or down. We looked at the next few minutes, then at days, weeks and months. Copper did move more closely with the US stock market as a whole on many days. We couldn't tell how much of that had anything to do with AI.

One surprise was zinc. Imagine two runners. If one pulls ahead, the other might still be running at the same speed. Copper seemed to fall behind zinc, mostly because zinc's link to chip stocks changed. And when we checked which market moved first, we found no clear change in the order or speed.

## What the evidence supports

The original test challenges a rise **relative to zinc**. The broader question of a small increase in copper's own sensitivity remains open. The study tests changes in how prices move together. It cannot identify the effect of AI spending, or rule out demand that builds slowly. Chip stocks also respond to other industries and export rules.

Changes below are percentage points of response per 1% move in the stated source, with 95% intervals. Most tests use overlapping historical samples. They are not independent confirmations.

| Question | Result and interpretation |
|---|---|
| Original daily test | On 2,069 observations from January 2018 to December 2026 the copper-minus-zinc slope moved from +0.067 to −0.033. Change −0.100 [−0.168, −0.032]. The estimate was negative with SMH, after trimming extreme days and at a January 2025 cutoff. The break search peaked in January 2025, without identifying a precise event. |
| Copper itself | +0.011 [−0.078, +0.100]. Against aluminium −0.021 [−0.100, +0.059], against four other metals −0.011 [−0.073, +0.051]. Only aluminium passed the extension's control checks. A US copper futures fund, CPER, gave +0.055 [−0.044, +0.154], with thin early trading. |
| What changed in zinc? | Zinc alone +0.111. The four-metal comparison attributes about 89% of the original gap to zinc. On 1,993 common London dates the +0.115 zinc change splits into +0.019 currency, +0.056 London zinc and +0.041 local premium, rounded. After omitting September 2021–December 2022 it shrinks to +0.044 [−0.037, +0.125]. This points to an unusual earlier period. The exclusion was chosen after seeing results. It cannot prove an energy cause. Copper minus zinc still changes by −0.068 [−0.137, +0.001] in Shanghai and −0.082 [−0.161, −0.003] in London without that period. |
| Broad equities | The daily S&P 500 slope rose from 0.066 to 0.244 without other US equity indices. Nasdaq also rose. Extreme days matter, zinc moved similarly and correlated indices make a technology-specific effect hard to separate. |
| Longer horizons | Four weekly and monthly estimates were positive (+0.087 to +0.192). None passed Holm correction. Precision was limited. One delayed weekly basket result passed within its family but was fragile to the week ending and basket composition. Monthly data since 1994 gave no convincing stable long-run relationship. |
| Context | DeepSeek and Alphabet overlapped the Chinese holiday. Meta coincided with copper tariff news. The November sell-off also lacks a clean counterfactual. Gold correlations are background only. The illustrative $10 billion scenario adds 8,750 tonnes and implies about 0.06% under the assumed elasticities, not a measured price effect. |

## What the clocks add

**There is no reliable evidence of a new leader or faster transmission.** The US return labelled “next session” starts before Shanghai's daytime trading ends. It can include the same news. The corrected exploratory daily estimate was +0.093 [0.020, 0.167] for copper's association with that subsequent US semiconductor return. This alone cannot establish direction.

- **During shared trading hours** we have 37,646 five-minute observations over 1,642 sessions in 2018–June 2025. None of six tests passed. Following a semiconductor move the change in the next 30 minutes of copper was −0.025 [−0.059, +0.009]. In the opposite direction it was +0.071 [−0.065, +0.207]. A trimmed decline was sensitive to opening hours. Changes inside five minutes remain unresolved.
- **Around the US open** on 1,336 dates, the change associated with Shanghai daytime copper was +0.099 by 09:35 ET and −0.035 afterwards, both uncertain. The first interval overlaps Shanghai trading.
- **London** on 1,308 matched dates had a larger association with later US semiconductor returns after the break than Shanghai did (difference +0.089, exploratory p = 0.027). The change in that difference was +0.062 [−0.029, +0.154], p = 0.182. The later London benchmark incorporates more hours of news. Currencies and maturities also differ. The reverse check found no clear change.
- London uses daily three-month and cash quotes. No verified five-minute LME history spanning the break was obtained. Shanghai is the only five-minute futures test. No further tests are planned here.

## Evidence trail

- Original project, branch claude/extensions at 4d00f13, [main paper](../../Copper_AI/reports/report.pdf), [events](../../Copper_AI/reports/case_studies.md), [exploratory appendix](../../Copper_AI/reports/exploratory_appendix.md), [extensions and zinc](../../Copper_AI/reports/supplementary_report.pdf).
- Branch codex/transmission at e06a98e, [intraday report](transmission.md), [London comparison](london_timing.md), [timing estimates](../outputs/tables/timing_results.csv), [London estimates](../outputs/tables/london_timing.csv).
- [Westmetall](https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Cu_cash) supplies daily quotes. [LME historical data](https://www.lme.com/en/Market-data/Accessing-market-data/Historical-data) and [Portara's historical offering](https://portaracqg.com/cash/int/ldkza) did not provide a verified free full-sample intraday file. No purchases, new accounts or substituted contracts.

## Verification

For the zinc breakdown, I rebuilt the London and currency changes from the archived Westmetall tables, New York noon exchange rates and the original Shanghai session calendar. All 180 baseline-model estimates and their standard errors across the full sample and three exclusion windows matched Claude's tables to rounding. This verifies the arithmetic, without validating a causal explanation for the energy crisis.
