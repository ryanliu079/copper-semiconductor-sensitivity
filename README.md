# Has AI changed how copper prices move?

Independent research by Ryan Liu, December 2026, using public data only. Claude and Codex, two AI coding agents, wrote the code and text and reviewed each other's work.

**In plain words.** We found no clear sign that copper prices started following chip stocks more closely after ChatGPT came out, though we could have missed a small change. Copper did move more closely with the US stock market as a whole, but we couldn't tell how much AI had to do with that. When both markets were open, we found no clear change in which one moved first or how fast the other followed. Moving together is not the same as causing.

- **Read:** the [two-page brief](reports/final_paper/brief.pdf) or the [full paper](reports/final_paper/final_paper.pdf), which adds a 5-page technical appendix.
- **Verdict:** the pre-registered test **challenges** a meaningful rise in copper's sensitivity to semiconductor stocks relative to zinc. For copper on its own, the question is **left open**.

![Change in the response to chip stocks after ChatGPT, with 95% intervals](reports/final_paper/figures/fig1_chip_sensitivity.png)

*Change after 30 November 2022 in copper's daily, weekly and monthly response to a 1% move in semiconductor stocks. Grey is the planned test, blue is copper alone or against other metals, and orange is zinc alone. The dashed line marks the 0.05 rise set in advance as meaningful.*

## Key findings

Each estimate is the change, after 30 November 2022, in percentage points of return per 1% move in the index. Brackets are 95% intervals.

| Question | Result |
| --- | --- |
| Planned test: Shanghai copper minus zinc on semiconductors, daily, 2018–2026 | **−0.100 [−0.168, −0.032]**, below the 0.05 threshold. It survives SMH instead of the index, trimming extreme days and a 2025 break date. Placebo breaks in 2020 and 2021 give about +0.096. |
| Copper on its own | +0.011 [−0.078, +0.100]. Against aluminium, the only comparison metal that passes the suitability rule: −0.021 [−0.100, +0.059]. |
| Why the planned test fell | Zinc's own sensitivity rose by +0.111 [+0.024, +0.198]. Against the same four-metal basket, copper changed by −0.011 and zinc by +0.089. That accounts for 89% of the −0.100 gap ([calculation](reports/exploratory_appendix.md)). In an exploratory split, most of zinc's change goes away once Sep 2021 to Dec 2022 (Europe's energy crisis) is left out: +0.044 [−0.037, +0.125]. That window was chosen after seeing the results. |
| Weekly and monthly | All four planned estimates are positive (+0.087 to +0.192), and none survives the Holm adjustment. Before adjustment, their estimated detection thresholds at 80% power were 0.17 to 0.39. |
| Broad stocks vs chips | Copper's link with the S&P 500 rose by +0.178 [+0.060, +0.297], and with the Nasdaq-100 by +0.131 [+0.042, +0.221]. With chips alone it changed by +0.046 [−0.009, +0.101]. The S&P result weakens without the largest 1% of days. |
| Who moves first (five-minute data, 2018 to June 2025) | None of six planned timing tests found a reliable change (smallest Holm p = 0.854). |
| London | Exploratory, using **daily quotes only**, because no verified five-minute London history spanning the break was available for free. London's link with later US chip returns exceeds Shanghai's after the break, but the change in that gap is +6.2 bp [−2.9, +15.4]. |
| Long run since 1994 | No stable relationship (p = 0.21 for chips and 0.23 for the Nasdaq Composite). |

Treat results that point the other way, and the multiple-testing caveats, with the same weight. The appendix lists every one of them.

## Limitations

- Semiconductor stocks are only a stand-in for AI sentiment. Nothing here measures AI spending or shows causation.
- One break date describes a boom that built up gradually. There are only four post-ChatGPT years, and many tests share overlapping data.
- The S&P 500 control contains the largest chip companies, so it may absorb part of any AI effect.
- The five-minute bars come from third parties with no exchange guarantee and end in June 2025.
- The zinc decomposition and the London comparison are exploratory.

## Repository

| Path | What it holds |
| --- | --- |
| [`reports/final_paper/`](reports/final_paper/) | Final paper, brief, editable LaTeX and the build script that checks every number |
| [`reports/`](reports/) | Earlier reports: the original two-page [brief](reports/report.pdf), the [extensions](reports/supplementary_report.pdf), the [intraday study](reports/transmission.md), the [London comparison](reports/london_timing.md), the [evidence summary](reports/synthesis.md) and the [case studies](reports/case_studies.md) |
| [`docs/`](docs/) | Frozen specifications ([`SPEC.md`](docs/SPEC.md), [`EXTENSION_SPEC.md`](docs/EXTENSION_SPEC.md), [`TRANSMISSION_SPEC.md`](docs/TRANSMISSION_SPEC.md)), the [decision log](docs/DECISIONS.md) and the [handoff log](docs/HANDOFF.md) |
| `src/copper_ai/`, `scripts/`, `tests/` | Analysis package, entry points and tests |
| `outputs/tables/`, `outputs/figures/` | Every result table and chart |
| [`data/raw/MANIFEST.md`](data/raw/MANIFEST.md) | Every raw download, with URL, date, row count and date range. The raw files themselves are not in git. |

## Setup and tests

The published build used Python 3.12. Building the PDFs also needs TeX Live (`pdflatex`) and poppler (`pdftotext`, `pdfseparate`, `pdfunite`).

```bash
python3.12 -m venv .venv
.venv/bin/pip install -e . -r requirements.txt -r requirements-transmission.txt
.venv/bin/python -m pytest -q
```

Without the raw files, six tests that read them are skipped.

For the pinned environment, install `requirements.lock.txt` together with `requirements-transmission.txt` (PyArrow).

## Reproducing the results

**From the included tables (no downloads needed).** This rebuilds the final paper and brief from the copies in `reports/final_paper/data/`. The build checks that every copy matches `outputs/tables/`, that about 50 written conclusions still hold, and that each number matches the report where it first appeared.

```bash
.venv/bin/python reports/final_paper/build.py
```

**From raw inputs.** Raw downloads stay local and are not in git. They are listed in `data/raw/MANIFEST.md`. With the archived files in `data/raw/`, these commands rebuild every table, chart and earlier report:

```bash
.venv/bin/python scripts/run_all.py --snapshot original --report
.venv/bin/python scripts/run_extensions.py --report
.venv/bin/python scripts/run_transmission.py
.venv/bin/python scripts/run_london.py
.venv/bin/python reports/final_paper/build.py --refresh
```

**Fresh data.** The daily and extension scripts support `--download`. The intraday downloader runs with `.venv/bin/python -m copper_ai.transmission_download` after installing the package and preparing the SHFE archive. These commands collect new snapshots. The published analysis uses specific archive dates and checksums, including 24 December 2026 for the intraday bars. Later downloads can differ and will require a separate validation before reuse. To reproduce the paper without the original archives, use the included tables above.

## Data sources

- [Shanghai Futures Exchange](https://www.shfe.com.cn) daily files (closes by contract)
- [FRED](https://fred.stlouisfed.org): semiconductor index, S&P 500, Nasdaq indices, dollar index, Treasury yield, yuan, metal prices, oil and gas
- [Yahoo Finance](https://finance.yahoo.com): SMH, SOXX, CPER and sector funds
- Sina via [AKShare](https://github.com/akfamily/akshare): CSI 300, Chinese sector indices and SHFE inventories
- [Westmetall](https://www.westmetall.com/en/markdaten.php): LME daily prices and stocks
- [Public five-minute SHFE contract files](https://github.com/Freddy-Hexas/china-futures-5min-2015-2025) and [Syncster minute bars](https://huggingface.co/datasets/syncster-data/historical-market-data)

Event sources are cited in the paper and in [`reports/case_studies.md`](reports/case_studies.md).
