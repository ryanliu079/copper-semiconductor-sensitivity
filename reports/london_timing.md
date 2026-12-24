# London copper and the subsequent US trading day

**London copper had a stronger association with subsequent semiconductor returns than Shanghai copper in the post-ChatGPT sample. The evidence for a change in that difference is inconclusive.** These are two distinct comparisons.

On 1,308 matched dates from 3 January 2018 to 27 June 2025, I compared a 1% copper move with the later semiconductor ETF (SMH) move from 09:35 to 16:00 New York time. The model controls for SPY over those hours and both funds' preceding US afternoon returns. The table reports basis points of SMH response per 1% copper move. All intervals are unadjusted 95% intervals from exploratory tests.

| Copper price | Before (863 dates) | From 30 Nov 2022 (445 dates) | Change | Change p |
|---|---:|---:|---:|---:|
| London three-month | 3.3 | 9.8 [3.3, 16.2] | +6.4 [−2.4, 15.3] | 0.153 |
| Shanghai futures | 0.7 | 0.9 [−7.9, 9.7] | +0.2 [−11.0, 11.4] | 0.971 |
| London minus Shanghai slopes | 2.6 | 8.9 [1.0, 16.7] | +6.2 [−2.9, 15.4] | 0.182 |
| London cash check | 3.1 | 8.7 [2.7, 14.7] | +5.6 [−2.7, 13.9] | 0.189 |

The paired test uses both estimates' daily errors together. The difference in the later sample has p = 0.027. The change in that difference has p = 0.182. A further check added after seeing these results includes both venues in one model. London's post-break coefficient remains positive, at 14.6 basis points [6.4, 22.8], but its change still includes zero. The strictly ordered reverse check on 970 dates also gives no clear change for either venue. Its US return is two calendar days earlier, so it cannot measure immediate transmission.

## Why London might look different

[Westmetall](https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Cu_cash) records daily cash and three-month quotes. The [LME official pricing window](https://www.lme.com/Market-data/Reports-and-data/LME-Official-Prices) ends before the US response window. London sees several more hours of news than the Shanghai 15:00 close, and the prices differ in currency and maturity. The Shanghai comparison here is same-contract close to close, unlike the earlier 09:05–15:00 daytime check. The three-month London quote rolls its maturity each day.

The London result could reflect information reaching both markets before US trading. Conditioning on the US market return measured over the response interval also makes this a descriptive association. It does not establish a tradable forecast, causality, an AI effect or five-minute transmission speed. Testing speed requires timestamped London trades or quotes.

[Design](../docs/LME_TIMING_SPEC.md) · [Estimates](../outputs/tables/london_timing.csv) · [Rebuild script](../scripts/run_london.py)

Run `.venv/bin/python scripts/run_london.py` from the transmission worktree using archived inputs. In the CSV, remaining is the main comparison, add_* splits the US return with common controls, late overlaps copper, early is strictly ordered and joint_posthoc includes both venues.
