# Appendix: was it copper or zinc, and when?

22 December 2026. **Exploratory:** these tests were planned after seeing the main result, but written down in `docs/EXPLORATORY_PLAN.md` before being run. The main verdict is unchanged.

## 1. The fall comes mostly from zinc

γ is the change in semiconductor sensitivity after 30 November 2022, with the same 2,069 observations and controls as the main test. The four-metal basket is the average of aluminium, lead, nickel and tin.

| Test | γ | 95% interval |
| --- | --- | --- |
| Copper − zinc (main result) | −0.100 | −0.168 to −0.032 |
| Copper − four-metal basket | −0.011 | −0.073 to +0.051 |
| Zinc − four-metal basket | +0.089 | +0.019 to +0.159 |
| Copper − five-metal basket (with zinc) | −0.029 | −0.085 to +0.027 |

The main result splits exactly: −0.100 = −0.011 − 0.089. About 89% of the estimated fall is zinc moving away from the other metals. Zinc is also the only one of the six metals whose own change has an interval above zero.

Under the reading fixed in advance, this is mostly a zinc story. It does not explain why zinc changed.

## 2. The break date does not single out ChatGPT

The search tried every date from May 2019 to August 2025.

| Series | Most likely break | p-value |
| --- | --- | --- |
| Copper − zinc | 9 January 2025 | 0.024 |
| Copper − five-metal basket | 9 January 2020 | 0.244 |
| Copper alone | 23 May 2019 | 0.069 |
| Zinc alone | 24 March 2023 | 0.099 |

Copper minus zinc has a break, but the most likely date is 488 observations after ChatGPT. Under the reading fixed in advance, the timing does not favour ChatGPT. The date is imprecise, though: the evidence is almost as strong from mid-2022 to 2025, including late 2022, so ChatGPT is not ruled out either. Copper alone and the copper-minus-basket series show no clear break at the 5% level.

## Limits

Several tests were run, so one may look significant by chance. A single break cannot describe a rise and later fall. The changes these tests could reliably detect are about 0.08 to 0.10, so smaller real changes could be missed. Trading in the selected nickel contract stopped for one day during the March 2022 nickel crisis.

Rerun with `python scripts/run_exploratory.py`.
