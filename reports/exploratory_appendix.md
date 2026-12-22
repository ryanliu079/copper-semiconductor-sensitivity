# Appendix: was it copper or zinc, and when?

22 December 2026. **Exploratory:** these tests were planned after seeing the main result, but written down in `docs/EXPLORATORY_PLAN.md` before being run. The CPER plan was written after sections 1 and 2 were known. The main verdict is unchanged.

## 1. The fall comes mostly from zinc

γ is the change in semiconductor sensitivity after 30 November 2022, with the same 2,069 observations and controls as the main test. The four-metal basket is the average of aluminium, lead, nickel and tin.

| Test | γ | 95% interval |
| --- | --- | --- |
| Copper − zinc (main result) | −0.100 | −0.168 to −0.032 |
| Copper − four-metal basket | −0.011 | −0.073 to +0.051 |
| Zinc − four-metal basket | +0.089 | +0.019 to +0.159 |
| Copper − five-metal basket (with zinc) | −0.029 | −0.085 to +0.027 |

Subtracting the zinc-minus-basket estimate from the copper-minus-basket estimate gives the main result. About 89% of the estimated fall is zinc moving away from the other metals. Zinc is also the only one of the six metals whose own change has an interval above zero.

Under the reading fixed in advance, this is mostly a zinc story. It does not explain why zinc changed.

## 2. The break date does not single out ChatGPT

The search tested every eligible observation from May 2019 to August 2025.

| Series | Date of maximum Wald statistic | p-value |
| --- | --- | --- |
| Copper − zinc | 9 January 2025 | 0.024 |
| Copper − five-metal basket | 9 January 2020 | 0.244 |
| Copper alone | 23 May 2019 | 0.069 |
| Zinc alone | 24 March 2023 | 0.099 |

The test finds evidence of a change in copper-minus-zinc sensitivity. The Wald statistic peaks 488 observations after ChatGPT. The p-value tests for a break across the search window and does not establish its exact date. Under the reading fixed in advance, the timing does not favour ChatGPT. The evidence is nearly as strong from late 2022 to mid-2023, weakens in 2024 and returns in early 2025, so ChatGPT is not ruled out either. Copper alone and the copper-minus-basket series show no clear break at the 5% level.

## 3. US-traded copper shows no clear change

CPER is a US copper futures fund that closes at 16:00 New York, the same time as semiconductor stocks. This removes the gap of several hours in the Shanghai test. It tests copper alone, with no zinc comparison.

| Test | γ | 95% interval | Observations |
| --- | --- | --- | --- |
| CPER, full sample (key test) | +0.055 | −0.044 to +0.154 | 2,066 |
| Without 25 Feb to 1 Aug 2025 (US copper tariff news) | +0.079 | −0.013 to +0.172 | 1,961 |
| Largest 1% of days dropped | +0.081 | −0.001 to +0.162 | 2,045 |
| SMH as the semiconductor factor | +0.061 | −0.043 to +0.166 | 2,066 |
| Placebo break, January 2020 | +0.120 | −0.015 to +0.254 | 1,126 |
| Placebo break, January 2021 | −0.039 | −0.189 to +0.110 | 1,126 |

Under the reading fixed in advance, there is no clear change. The interval includes both zero and 0.05, so this neither shows a rise nor rules one out. The full-sample and tariff-window estimates are positive, but the January 2020 placebo is larger than the key estimate, and the two placebos are imprecise and differ in sign.

CPER traded thinly at first (a median of 5,100 shares a day in 2018, against 543,600 in 2026 through 18 December). Out-of-date early prices could understate the sensitivity before ChatGPT and push γ up. Volume was zero on 6 sessions, well under the 2% limit set in advance.

## Limits

Several tests were run, so one may look significant by chance. A single break cannot describe a rise and later fall. The change each test could reliably detect (2.8 standard errors) is about 0.08 to 0.10 for the copper-minus-zinc and basket tests, 0.13 for Shanghai copper alone and 0.14 for CPER, so smaller real changes could be missed. Trading in the selected nickel contract stopped for one day during the March 2022 nickel crisis.

Rebuild these tables with `python scripts/run_all.py --snapshot original --report`.
