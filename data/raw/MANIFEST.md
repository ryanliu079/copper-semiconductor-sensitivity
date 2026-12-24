# Raw data manifest

One row per download. Files in `data/raw/` are never edited after saving.
Filename pattern: `<source>_<series>_<YYYY-MM-DD download date>.<ext>`

| File | Source URL | Downloaded | Agent | Rows | First date | Last date | Duplicates | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `fred_DGS10_2026-12-22.csv` | https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10&cosd=2017-12-01 | 2026-12-22 | Claude | 2361 | 2017-12-01 | 2026-12-18 | 0 | 100 blank |
| `fred_DTWEXBGS_2026-12-22.csv` | https://fred.stlouisfed.org/graph/fredgraph.csv?id=DTWEXBGS&cosd=2017-12-01 | 2026-12-22 | Claude | 2361 | 2017-12-01 | 2026-12-18 | 0 | 104 blank |
| `fred_NASDAQSOX_2026-12-22.csv` | https://fred.stlouisfed.org/graph/fredgraph.csv?id=NASDAQSOX&cosd=2017-12-01 | 2026-12-22 | Claude | 2361 | 2017-12-01 | 2026-12-18 | 0 | 87 blank |
| `fred_SP500_2026-12-22.csv` | https://fred.stlouisfed.org/graph/fredgraph.csv?id=SP500&cosd=2017-12-01 | 2026-12-22 | Claude | 2361 | 2017-12-01 | 2026-12-18 | 0 | 87 blank |
| `yahoo_CPER_2026-12-22.csv` | https://finance.yahoo.com/quote/CPER/history/ | 2026-12-22 | Claude | 2275 | 2017-12-01 | 2026-12-21 | 0 | Raw and dividend-adjusted closes. Splits: none. Close blank on 2026-12-21 |
| `yahoo_SMH_2026-12-22.csv` | https://finance.yahoo.com/quote/SMH/history/ | 2026-12-22 | Claude | 2275 | 2017-12-01 | 2026-12-21 | 0 | Raw and dividend-adjusted closes. Splits: 2023-05-05 2:1 |
| `yahoo_SOXX_2026-12-22.csv` | https://finance.yahoo.com/quote/SOXX/history/ | 2026-12-22 | Claude | 2275 | 2017-12-01 | 2026-12-21 | 0 | Raw and dividend-adjusted closes. Splits: 2024-03-07 3:1, 2026-11-05 3:1 |
| `sina_sh000300_2026-12-22.csv` | AKShare 1.20.88 `index_zh_daily_sina('sh000300')` | 2026-12-22 | Claude | 6056 | 2002-01-04 | 2026-12-21 | 0 | Full history |
| `shfe_daily_20261201_2026-12-22.json` | https://www.shfe.com.cn/data/tradedata/future/dailydata/kx20261201.dat | 2026-12-22 | Claude | 44 | 2026-12-01 | 2026-12-01 | 0 | Rows count CU, ZN, AL, AU contracts only |
| `shfe_daily_20261202_2026-12-22.json` | https://www.shfe.com.cn/data/tradedata/future/dailydata/kx20261202.dat | 2026-12-22 | Claude | 44 | 2026-12-02 | 2026-12-02 | 0 | Rows count CU, ZN, AL, AU contracts only |
| `shfe_daily_20261203_2026-12-22.json` | https://www.shfe.com.cn/data/tradedata/future/dailydata/kx20261203.dat | 2026-12-22 | Claude | 44 | 2026-12-03 | 2026-12-03 | 0 | Rows count CU, ZN, AL, AU contracts only |
| `shfe_daily_20261204_2026-12-22.json` | https://www.shfe.com.cn/data/tradedata/future/dailydata/kx20261204.dat | 2026-12-22 | Claude | 44 | 2026-12-04 | 2026-12-04 | 0 | Rows count CU, ZN, AL, AU contracts only |
| `shfe_daily_20261207_2026-12-22.json` | https://www.shfe.com.cn/data/tradedata/future/dailydata/kx20261207.dat | 2026-12-22 | Claude | 44 | 2026-12-07 | 2026-12-07 | 0 | Rows count CU, ZN, AL, AU contracts only |
| `shfe_daily_20261208_2026-12-22.json` | https://www.shfe.com.cn/data/tradedata/future/dailydata/kx20261208.dat | 2026-12-22 | Claude | 44 | 2026-12-08 | 2026-12-08 | 0 | Rows count CU, ZN, AL, AU contracts only |
| `shfe_daily_20261209_2026-12-22.json` | https://www.shfe.com.cn/data/tradedata/future/dailydata/kx20261209.dat | 2026-12-22 | Claude | 44 | 2026-12-09 | 2026-12-09 | 0 | Rows count CU, ZN, AL, AU contracts only |
| `shfe_daily_20261210_2026-12-22.json` | https://www.shfe.com.cn/data/tradedata/future/dailydata/kx20261210.dat | 2026-12-22 | Claude | 44 | 2026-12-10 | 2026-12-10 | 0 | Rows count CU, ZN, AL, AU contracts only |
| `shfe_daily_20261211_2026-12-22.json` | https://www.shfe.com.cn/data/tradedata/future/dailydata/kx20261211.dat | 2026-12-22 | Claude | 44 | 2026-12-11 | 2026-12-11 | 0 | Rows count CU, ZN, AL, AU contracts only |
| `shfe_daily_20261214_2026-12-22.json` | https://www.shfe.com.cn/data/tradedata/future/dailydata/kx20261214.dat | 2026-12-22 | Claude | 44 | 2026-12-14 | 2026-12-14 | 0 | Rows count CU, ZN, AL, AU contracts only |
| `shfe_daily_20261215_2026-12-22.json` | https://www.shfe.com.cn/data/tradedata/future/dailydata/kx20261215.dat | 2026-12-22 | Claude | 44 | 2026-12-15 | 2026-12-15 | 0 | Rows count CU, ZN, AL, AU contracts only |
| `shfe_daily_20261216_2026-12-22.json` | https://www.shfe.com.cn/data/tradedata/future/dailydata/kx20261216.dat | 2026-12-22 | Claude | 44 | 2026-12-16 | 2026-12-16 | 0 | Rows count CU, ZN, AL, AU contracts only |
| `shfe_daily_20261217_2026-12-22.json` | https://www.shfe.com.cn/data/tradedata/future/dailydata/kx20261217.dat | 2026-12-22 | Claude | 44 | 2026-12-17 | 2026-12-17 | 0 | Rows count CU, ZN, AL, AU contracts only |
| `shfe_daily_20261218_2026-12-22.json` | https://www.shfe.com.cn/data/tradedata/future/dailydata/kx20261218.dat | 2026-12-22 | Claude | 44 | 2026-12-18 | 2026-12-18 | 0 | Rows count CU, ZN, AL, AU contracts only |
| `shfe_daily_20261221_2026-12-22.json` | https://www.shfe.com.cn/data/tradedata/future/dailydata/kx20261221.dat | 2026-12-22 | Claude | 44 | 2026-12-21 | 2026-12-21 | 0 | Rows count CU, ZN, AL, AU contracts only |
| `shfe_futures_2017_2026-12-22.zip` | https://www.shfe.com.cn/reports/tradedata/datadownload/historicaldata/futures/202401/P020240119585862827439.zip | 2026-12-22 | Claude | 10736 | 2017-01-03 | 2017-12-29 | 0 | Rows count CU, ZN, AL, AU contracts only |
| `shfe_futures_2018_2026-12-22.zip` | https://www.shfe.com.cn/reports/tradedata/datadownload/historicaldata/futures/202401/P020240119586086733906.zip | 2026-12-22 | Claude | 10692 | 2018-01-02 | 2018-12-28 | 0 | Rows count CU, ZN, AL, AU contracts only |
| `shfe_futures_2019_2026-12-22.zip` | https://www.shfe.com.cn/reports/tradedata/datadownload/historicaldata/futures/202401/P020240119586374207845.zip | 2026-12-22 | Claude | 10736 | 2019-01-02 | 2019-12-31 | 0 | Rows count CU, ZN, AL, AU contracts only |
| `shfe_futures_2020_2026-12-22.zip` | https://www.shfe.com.cn/reports/tradedata/datadownload/historicaldata/futures/202401/P020240119586621179538.zip | 2026-12-22 | Claude | 10692 | 2020-01-02 | 2020-12-31 | 0 | Rows count CU, ZN, AL, AU contracts only |
| `shfe_futures_2021_2026-12-22.zip` | https://www.shfe.com.cn/reports/tradedata/datadownload/historicaldata/futures/202401/P020240119586875148395.zip | 2026-12-22 | Claude | 10692 | 2021-01-04 | 2021-12-31 | 0 | Rows count CU, ZN, AL, AU contracts only |
| `shfe_futures_2022_2026-12-22.zip` | https://www.shfe.com.cn/reports/tradedata/datadownload/historicaldata/futures/202401/P020240119587093379978.zip | 2026-12-22 | Claude | 10648 | 2022-01-04 | 2022-12-30 | 0 | Rows count CU, ZN, AL, AU contracts only |
| `shfe_futures_2023_2026-12-22.zip` | https://www.shfe.com.cn/reports/tradedata/datadownload/historicaldata/futures/202401/P020240119587353273027.zip | 2026-12-22 | Claude | 10648 | 2023-01-03 | 2023-12-29 | 0 | Rows count CU, ZN, AL, AU contracts only |
| `shfe_futures_2024_2026-12-22.zip` | https://www.shfe.com.cn/reports/tradedata/datadownload/historicaldata/futures/202501/P020250103380580546440.zip | 2026-12-22 | Claude | 10648 | 2024-01-02 | 2024-12-31 | 0 | Rows count CU, ZN, AL, AU contracts only |
| `shfe_futures_2025_2026-12-22.zip` | https://www.shfe.com.cn/reports/tradedata/datadownload/historicaldata/futures/202601/P020260317382428557825.zip | 2026-12-22 | Claude | 10692 | 2025-01-02 | 2025-12-31 | 0 | Rows count CU, ZN, AL, AU contracts only |
| `shfe_futures_2026_2026-12-22.zip` | https://www.shfe.com.cn/reports/tradedata/datadownload/annualdata/annualdata_futures/202602/P020261203386104534808.zip | 2026-12-22 | Claude | 9636 | 2026-01-05 | 2026-11-30 | 0 | Rows count CU, ZN, AL, AU contracts only |
| `extension/2026-12-24/fred_NASDAQCOM_2026-12-24.csv` | https://fred.stlouisfed.org/graph/fredgraph.csv?id=NASDAQCOM&cosd=1990-01-01 | 2026-12-24 | Claude | 9645 | 1990-01-02 | 2026-12-23 | 0 | 331 blank |
| `extension/2026-12-24/fred_NASDAQ100_2026-12-24.csv` | https://fred.stlouisfed.org/graph/fredgraph.csv?id=NASDAQ100&cosd=1990-01-01 | 2026-12-24 | Claude | 9645 | 1990-01-02 | 2026-12-23 | 0 | 330 blank |
| `extension/2026-12-24/fred_DCOILWTICO_2026-12-24.csv` | https://fred.stlouisfed.org/graph/fredgraph.csv?id=DCOILWTICO&cosd=1990-01-01 | 2026-12-24 | Claude | 9646 | 1990-01-02 | 2026-12-22 | 0 | 1037 blank |
| `extension/2026-12-24/fred_DHHNGSP_2026-12-24.csv` | https://fred.stlouisfed.org/graph/fredgraph.csv?id=DHHNGSP&cosd=1990-01-01 | 2026-12-24 | Claude | 7815 | 1997-01-07 | 2026-12-22 | 0 | 2059 blank |
| `extension/2026-12-24/fred_PCOPPUSDM_2026-12-24.csv` | https://fred.stlouisfed.org/graph/fredgraph.csv?id=PCOPPUSDM&cosd=1990-01-01 | 2026-12-24 | Claude | 419 | 1992-01-01 | 2026-11-01 | 0 | 0 blank |
| `extension/2026-12-24/fred_PZINCUSDM_2026-12-24.csv` | https://fred.stlouisfed.org/graph/fredgraph.csv?id=PZINCUSDM&cosd=1990-01-01 | 2026-12-24 | Claude | 419 | 1992-01-01 | 2026-11-01 | 0 | 0 blank |
| `extension/2026-12-24/fred_PALUMUSDM_2026-12-24.csv` | https://fred.stlouisfed.org/graph/fredgraph.csv?id=PALUMUSDM&cosd=1990-01-01 | 2026-12-24 | Claude | 419 | 1992-01-01 | 2026-11-01 | 0 | 0 blank |
| `extension/2026-12-24/fred_PLEADUSDM_2026-12-24.csv` | https://fred.stlouisfed.org/graph/fredgraph.csv?id=PLEADUSDM&cosd=1990-01-01 | 2026-12-24 | Claude | 419 | 1992-01-01 | 2026-11-01 | 0 | 0 blank |
| `extension/2026-12-24/fred_PNICKUSDM_2026-12-24.csv` | https://fred.stlouisfed.org/graph/fredgraph.csv?id=PNICKUSDM&cosd=1990-01-01 | 2026-12-24 | Claude | 419 | 1992-01-01 | 2026-11-01 | 0 | 0 blank |
| `extension/2026-12-24/fred_PTINUSDM_2026-12-24.csv` | https://fred.stlouisfed.org/graph/fredgraph.csv?id=PTINUSDM&cosd=1990-01-01 | 2026-12-24 | Claude | 419 | 1992-01-01 | 2026-11-01 | 0 | 0 blank |
| `extension/2026-12-24/fred_CPIAUCSL_2026-12-24.csv` | https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCSL&cosd=1990-01-01 | 2026-12-24 | Claude | 443 | 1990-01-01 | 2026-11-01 | 0 | 1 blank |
| `extension/2026-12-24/yahoo_XLI_2026-12-24.csv` | https://finance.yahoo.com/quote/XLI/history/ | 2026-12-24 | Claude | 2277 | 2017-12-01 | 2026-12-23 | 0 |  |
| `extension/2026-12-24/yahoo_PAVE_2026-12-24.csv` | https://finance.yahoo.com/quote/PAVE/history/ | 2026-12-24 | Claude | 2277 | 2017-12-01 | 2026-12-23 | 0 |  |
| `extension/2026-12-24/yahoo_XLB_2026-12-24.csv` | https://finance.yahoo.com/quote/XLB/history/ | 2026-12-24 | Claude | 2277 | 2017-12-01 | 2026-12-23 | 0 |  |
| `extension/2026-12-24/yahoo_IYT_2026-12-24.csv` | https://finance.yahoo.com/quote/IYT/history/ | 2026-12-24 | Claude | 2277 | 2017-12-01 | 2026-12-23 | 0 |  |
| `extension/2026-12-24/yahoo_RSP_2026-12-24.csv` | https://finance.yahoo.com/quote/RSP/history/ | 2026-12-24 | Claude | 2277 | 2017-12-01 | 2026-12-23 | 0 |  |
| `extension/2026-12-24/yahoo_XME_2026-12-24.csv` | https://finance.yahoo.com/quote/XME/history/ | 2026-12-24 | Claude | 2277 | 2017-12-01 | 2026-12-23 | 0 |  |
| `extension/2026-12-24/yahoo_TTFF_2026-12-24.csv` | https://finance.yahoo.com/quote/TTF=F/history/ | 2026-12-24 | Claude | 2279 | 2017-12-01 | 2026-12-23 | 0 |  |
| `extension/2026-12-24/yahoo_idxSOX_2026-12-24.csv` | https://finance.yahoo.com/quote/^SOX/history/ | 2026-12-24 | Claude | 8216 | 1994-05-04 | 2026-12-23 | 0 |  |
| `extension/2026-12-24/yahoo_idxIXIC_2026-12-24.csv` | https://finance.yahoo.com/quote/^IXIC/history/ | 2026-12-24 | Claude | 9313 | 1990-01-02 | 2026-12-23 | 0 |  |
| `extension/2026-12-24/yahoo_idxNDX_2026-12-24.csv` | https://finance.yahoo.com/quote/^NDX/history/ | 2026-12-24 | Claude | 9313 | 1990-01-02 | 2026-12-23 | 0 |  |
| `extension/2026-12-24/yahoo_idxGSPC_2026-12-24.csv` | https://finance.yahoo.com/quote/^GSPC/history/ | 2026-12-24 | Claude | 9313 | 1990-01-02 | 2026-12-23 | 0 |  |
| `extension/2026-12-24/sina_sz399995_2026-12-24.csv` | AKShare `index_zh_daily_sina('sz399995')` | 2026-12-24 | Claude | 2801 | 2015-06-16 | 2026-12-23 | 0 |  |
| `extension/2026-12-24/sina_sz399393_2026-12-24.csv` | AKShare `index_zh_daily_sina('sz399393')` | 2026-12-24 | Claude | 3484 | 2012-08-20 | 2026-12-23 | 0 |  |
| `extension/2026-12-24/sina_sz399233_2026-12-24.csv` | AKShare `index_zh_daily_sina('sz399233')` | 2026-12-24 | Claude | 3357 | 2013-03-04 | 2026-12-23 | 0 |  |
| `extension/2026-12-24/shfestock_cu_2026-12-24.csv` | AKShare `futures_inventory_99('铜')` | 2026-12-24 | Claude | 1187 | 2005-01-14 | 2026-12-18 | 0 |  |
| `extension/2026-12-24/shfestock_zn_2026-12-24.csv` | AKShare `futures_inventory_99('锌')` | 2026-12-24 | Claude | 1078 | 2007-04-06 | 2026-12-18 | 0 |  |
| `extension/2026-12-24/shfestock_al_2026-12-24.csv` | AKShare `futures_inventory_99('铝')` | 2026-12-24 | Claude | 1184 | 2005-01-14 | 2026-12-18 | 0 |  |
| `extension/2026-12-24/macro_china_pmi_2026-12-24.csv` | AKShare `macro_china_pmi()` | 2026-12-24 | Claude | 227 | 2008-01-01 | 2026-11-01 | 0 |  |
| `extension/2026-12-24/macro_china_industrial_value_added_2026-12-24.csv` | AKShare `macro_china_industrial_value_added()` | 2026-12-24 | Claude | 208 | 2008-02-01 | 2026-11-01 | 0 |  |
| `extension/2026-12-24/macro_china_ppi_2026-12-24.csv` | AKShare `macro_china_ppi()` | 2026-12-24 | Claude | 251 | 2006-01-01 | 2026-11-01 | 0 |  |
| `extension/2026-12-24/westmetall_cu_2017_2026-12-24.html` | https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Cu_cash&year=2017 | 2026-12-24 | Claude | 252 | 2017-01-03 | 2017-12-29 | 0 | cash, 3-month and stock |
| `extension/2026-12-24/westmetall_cu_2018_2026-12-24.html` | https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Cu_cash&year=2018 | 2026-12-24 | Claude | 253 | 2018-01-02 | 2018-12-31 | 0 | cash, 3-month and stock |
| `extension/2026-12-24/westmetall_cu_2019_2026-12-24.html` | https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Cu_cash&year=2019 | 2026-12-24 | Claude | 253 | 2019-01-02 | 2019-12-31 | 0 | cash, 3-month and stock |
| `extension/2026-12-24/westmetall_cu_2020_2026-12-24.html` | https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Cu_cash&year=2020 | 2026-12-24 | Claude | 254 | 2020-01-02 | 2020-12-31 | 0 | cash, 3-month and stock |
| `extension/2026-12-24/westmetall_cu_2021_2026-12-24.html` | https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Cu_cash&year=2021 | 2026-12-24 | Claude | 253 | 2021-01-04 | 2021-12-31 | 0 | cash, 3-month and stock |
| `extension/2026-12-24/westmetall_cu_2022_2026-12-24.html` | https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Cu_cash&year=2022 | 2026-12-24 | Claude | 251 | 2022-01-04 | 2022-12-30 | 0 | cash, 3-month and stock |
| `extension/2026-12-24/westmetall_cu_2023_2026-12-24.html` | https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Cu_cash&year=2023 | 2026-12-24 | Claude | 251 | 2023-01-03 | 2023-12-29 | 0 | cash, 3-month and stock |
| `extension/2026-12-24/westmetall_cu_2024_2026-12-24.html` | https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Cu_cash&year=2024 | 2026-12-24 | Claude | 254 | 2024-01-02 | 2024-12-31 | 0 | cash, 3-month and stock |
| `extension/2026-12-24/westmetall_cu_2025_2026-12-24.html` | https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Cu_cash&year=2025 | 2026-12-24 | Claude | 253 | 2025-01-02 | 2025-12-31 | 0 | cash, 3-month and stock |
| `extension/2026-12-24/westmetall_cu_2026_2026-12-24.html` | https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Cu_cash&year=2026 | 2026-12-24 | Claude | 249 | 2026-01-02 | 2026-12-23 | 0 | cash, 3-month and stock |
| `extension/2026-12-24/westmetall_zn_2017_2026-12-24.html` | https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Zn_cash&year=2017 | 2026-12-24 | Claude | 252 | 2017-01-03 | 2017-12-29 | 0 | cash, 3-month and stock |
| `extension/2026-12-24/westmetall_zn_2018_2026-12-24.html` | https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Zn_cash&year=2018 | 2026-12-24 | Claude | 253 | 2018-01-02 | 2018-12-31 | 0 | cash, 3-month and stock |
| `extension/2026-12-24/westmetall_zn_2019_2026-12-24.html` | https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Zn_cash&year=2019 | 2026-12-24 | Claude | 253 | 2019-01-02 | 2019-12-31 | 0 | cash, 3-month and stock |
| `extension/2026-12-24/westmetall_zn_2020_2026-12-24.html` | https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Zn_cash&year=2020 | 2026-12-24 | Claude | 254 | 2020-01-02 | 2020-12-31 | 0 | cash, 3-month and stock |
| `extension/2026-12-24/westmetall_zn_2021_2026-12-24.html` | https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Zn_cash&year=2021 | 2026-12-24 | Claude | 253 | 2021-01-04 | 2021-12-31 | 0 | cash, 3-month and stock |
| `extension/2026-12-24/westmetall_zn_2022_2026-12-24.html` | https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Zn_cash&year=2022 | 2026-12-24 | Claude | 251 | 2022-01-04 | 2022-12-30 | 0 | cash, 3-month and stock |
| `extension/2026-12-24/westmetall_zn_2023_2026-12-24.html` | https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Zn_cash&year=2023 | 2026-12-24 | Claude | 251 | 2023-01-03 | 2023-12-29 | 0 | cash, 3-month and stock |
| `extension/2026-12-24/westmetall_zn_2024_2026-12-24.html` | https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Zn_cash&year=2024 | 2026-12-24 | Claude | 254 | 2024-01-02 | 2024-12-31 | 0 | cash, 3-month and stock |
| `extension/2026-12-24/westmetall_zn_2025_2026-12-24.html` | https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Zn_cash&year=2025 | 2026-12-24 | Claude | 253 | 2025-01-02 | 2025-12-31 | 0 | cash, 3-month and stock |
| `extension/2026-12-24/westmetall_zn_2026_2026-12-24.html` | https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Zn_cash&year=2026 | 2026-12-24 | Claude | 249 | 2026-01-02 | 2026-12-23 | 0 | cash, 3-month and stock |
| `extension/2026-12-24/westmetall_al_2017_2026-12-24.html` | https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Al_cash&year=2017 | 2026-12-24 | Claude | 252 | 2017-01-03 | 2017-12-29 | 0 | cash, 3-month and stock |
| `extension/2026-12-24/westmetall_al_2018_2026-12-24.html` | https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Al_cash&year=2018 | 2026-12-24 | Claude | 253 | 2018-01-02 | 2018-12-31 | 0 | cash, 3-month and stock |
| `extension/2026-12-24/westmetall_al_2019_2026-12-24.html` | https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Al_cash&year=2019 | 2026-12-24 | Claude | 253 | 2019-01-02 | 2019-12-31 | 0 | cash, 3-month and stock |
| `extension/2026-12-24/westmetall_al_2020_2026-12-24.html` | https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Al_cash&year=2020 | 2026-12-24 | Claude | 254 | 2020-01-02 | 2020-12-31 | 0 | cash, 3-month and stock |
| `extension/2026-12-24/westmetall_al_2021_2026-12-24.html` | https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Al_cash&year=2021 | 2026-12-24 | Claude | 253 | 2021-01-04 | 2021-12-31 | 0 | cash, 3-month and stock |
| `extension/2026-12-24/westmetall_al_2022_2026-12-24.html` | https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Al_cash&year=2022 | 2026-12-24 | Claude | 251 | 2022-01-04 | 2022-12-30 | 0 | cash, 3-month and stock |
| `extension/2026-12-24/westmetall_al_2023_2026-12-24.html` | https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Al_cash&year=2023 | 2026-12-24 | Claude | 251 | 2023-01-03 | 2023-12-29 | 0 | cash, 3-month and stock |
| `extension/2026-12-24/westmetall_al_2024_2026-12-24.html` | https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Al_cash&year=2024 | 2026-12-24 | Claude | 254 | 2024-01-02 | 2024-12-31 | 0 | cash, 3-month and stock |
| `extension/2026-12-24/westmetall_al_2025_2026-12-24.html` | https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Al_cash&year=2025 | 2026-12-24 | Claude | 253 | 2025-01-02 | 2025-12-31 | 0 | cash, 3-month and stock |
| `extension/2026-12-24/westmetall_al_2026_2026-12-24.html` | https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Al_cash&year=2026 | 2026-12-24 | Claude | 249 | 2026-01-02 | 2026-12-23 | 0 | cash, 3-month and stock |
| `extension_fx/2026-12-24/fred_DEXCHUS_2026-12-24.csv` | https://fred.stlouisfed.org/graph/fredgraph.csv?id=DEXCHUS&cosd=1990-01-01 | 2026-12-24 | Claude | 9644 | 1990-01-02 | 2026-12-18 | 0 | 429 blank |

## Transmission study downloads (Codex, codex/transmission)

Five-minute SHFE copper bars and one-minute US ETF bars, saved in `data/raw/` of the checkout that downloaded them (`scripts/run_transmission.py --download`).

- syncster_SMH_2026-12-24.parquet [SMH](https://huggingface.co/datasets/syncster-data/historical-market-data/resolve/main/data/stocks/1m/S/SMH.parquet) downloaded 2026-12-24, 1098895 rows, 2016-01-04 14:30:00+00:00 through 2026-10-23 19:59:00+00:00, 0 duplicate timestamps, SHA256 604ed3d06ec08e7246811961f47bbf25d52befdadd4065debfcabbb5258d5032

- syncster_SPY_2026-12-24.parquet [SPY](https://huggingface.co/datasets/syncster-data/historical-market-data/resolve/main/data/stocks/1m/S/SPY.parquet) downloaded 2026-12-24, 1114594 rows, 2016-01-04 14:30:00+00:00 through 2026-10-23 19:59:00+00:00, 0 duplicate timestamps, SHA256 267e48ab348dcf71003d73247e7ac692c5c73fab176db9bd2248cdd16f0a2f2a

- syncster_CPER_2026-12-24.parquet [CPER](https://huggingface.co/datasets/syncster-data/historical-market-data/resolve/main/data/stocks/1m/C/CPER.parquet) downloaded 2026-12-24, 280745 rows, 2016-01-04 14:30:00+00:00 through 2026-10-23 23:23:00+00:00, 0 duplicate timestamps, SHA256 371e72c197fb4a446738696dd0d2a4c05491a53e104a9add53582b03e8539147

- syncster_SOXX_2026-12-24.parquet [SOXX](https://huggingface.co/datasets/syncster-data/historical-market-data/resolve/main/data/stocks/1m/S/SOXX.parquet) downloaded 2026-12-24, 1005829 rows, 2016-01-04 14:30:00+00:00 through 2026-10-23 19:59:00+00:00, 0 duplicate timestamps, SHA256 2a9b1d1f67c6b660604c54a05f05708be139774c5214c10ac030fca610cb32b4

- hexas_CU1803_2026-12-24.csv [CU1803](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU1803.csv) downloaded 2026-12-24, 22497 rows, 2017-03-15 21:00:00 through 2018-03-15 14:55:00, 0 duplicate timestamps, SHA256 3222fa4b65bfcbf7645bf99a6657651d5f477926d8457fe4f49808f16a596657

- hexas_CU1804_2026-12-24.csv [CU1804](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU1804.csv) downloaded 2026-12-24, 22404 rows, 2017-04-17 21:00:00 through 2018-04-16 14:55:00, 0 duplicate timestamps, SHA256 baf27da960f41066d94b90b8702b8cb7388e962f2c78007ec350f70731eb7499

- hexas_CU1805_2026-12-24.csv [CU1805](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU1805.csv) downloaded 2026-12-24, 22404 rows, 2017-05-15 21:00:00 through 2018-05-15 14:55:00, 0 duplicate timestamps, SHA256 0b01657ff29dbfc1f7adbe16915dff598bc81b969d0686683fc518b83140909f

- hexas_CU1806_2026-12-24.csv [CU1806](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU1806.csv) downloaded 2026-12-24, 22638 rows, 2017-06-15 21:00:00 through 2018-06-15 14:55:00, 0 duplicate timestamps, SHA256 93a5db069143c53061f51845ea4e8657f45f1bf7b6921a1909eb209fcc36d8b9

- hexas_CU1807_2026-12-24.csv [CU1807](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU1807.csv) downloaded 2026-12-24, 22404 rows, 2017-07-17 21:00:00 through 2018-07-16 14:55:00, 0 duplicate timestamps, SHA256 d90845db9f119f30a9ddcdb21da029889a21cb4c906c910609e0a120471a06ea

- hexas_CU1808_2026-12-24.csv [CU1808](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU1808.csv) downloaded 2026-12-24, 22497 rows, 2017-08-15 21:00:00 through 2018-08-15 14:55:00, 0 duplicate timestamps, SHA256 ccb7ec79d93e2979820d88bb36babb98333b0c65bc78647f881b07c9bb99225f

- hexas_CU1809_2026-12-24.csv [CU1809](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU1809.csv) downloaded 2026-12-24, 22497 rows, 2017-09-15 21:00:00 through 2018-09-17 14:55:00, 0 duplicate timestamps, SHA256 51724bf62d595b33b9ef55528b93de9885e836724e019dc813681837d5df5626

- hexas_CU1810_2026-12-24.csv [CU1810](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU1810.csv) downloaded 2026-12-24, 22263 rows, 2017-10-16 21:00:00 through 2018-10-15 14:55:00, 0 duplicate timestamps, SHA256 23e3e1d9b5383db11c519597b5c5b5f0a3873ff976f82817df226e98cb64f2e6

- hexas_CU1811_2026-12-24.csv [CU1811](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU1811.csv) downloaded 2026-12-24, 22356 rows, 2017-11-15 21:00:00 through 2018-11-15 14:55:00, 0 duplicate timestamps, SHA256 5e05239c4f470c0613eabc0ac286382baa220f1faa880fe27de0add71dd0d807

- hexas_CU1812_2026-12-24.csv [CU1812](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU1812.csv) downloaded 2026-12-24, 22356 rows, 2017-12-15 21:00:00 through 2018-12-17 14:55:00, 0 duplicate timestamps, SHA256 3a624b7b37f937eaae2237b73efccedf5091b167282b1da397ba069854ddbab9

- hexas_CU1901_2026-12-24.csv [CU1901](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU1901.csv) downloaded 2026-12-24, 22263 rows, 2018-01-15 21:00:00 through 2019-01-15 14:55:00, 0 duplicate timestamps, SHA256 fa587698fa8c75faa72588798f403acd43737b14fd72facc0b8681814dbb471b

- hexas_CU1902_2026-12-24.csv [CU1902](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU1902.csv) downloaded 2026-12-24, 22122 rows, 2018-02-09 21:00:00 through 2019-02-15 14:55:00, 0 duplicate timestamps, SHA256 bf5da2451b098a678b07857d9769bb83f330d5ee34f3d8f646f654909ba656c0

- hexas_CU1903_2026-12-24.csv [CU1903](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU1903.csv) downloaded 2026-12-24, 22263 rows, 2018-03-15 21:00:00 through 2019-03-15 14:55:00, 0 duplicate timestamps, SHA256 d3e03595369987f47b1192c9b94f4f9a20aae21c962839b5ccbd27306113e3d7

- hexas_CU1904_2026-12-24.csv [CU1904](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU1904.csv) downloaded 2026-12-24, 22263 rows, 2018-04-16 21:00:00 through 2019-04-15 14:55:00, 0 duplicate timestamps, SHA256 6d8c7158b7e848694aad51588efeba53cfd254be5ad7c0cae2d7d1c508538bfb

- hexas_CU1905_2026-12-24.csv [CU1905](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU1905.csv) downloaded 2026-12-24, 22263 rows, 2018-05-15 21:00:00 through 2019-05-15 14:55:00, 0 duplicate timestamps, SHA256 f2a955bf27bb4a11c919f36a3b0234e13b11d6e8eb32ebf254b1e918375007e1

- hexas_CU1906_2026-12-24.csv [CU1906](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU1906.csv) downloaded 2026-12-24, 22122 rows, 2018-06-19 09:00:00 through 2019-06-17 14:55:00, 0 duplicate timestamps, SHA256 4f729004e5ed5d26ad992e91cb40d891432920b201906a0f91e722ed59f57d93

- hexas_CU1907_2026-12-24.csv [CU1907](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU1907.csv) downloaded 2026-12-24, 22170 rows, 2018-07-16 21:00:00 through 2019-07-15 14:55:00, 0 duplicate timestamps, SHA256 bb9b4c038797450a9580b796032d6a6f7b5013c656e6f8a1f5f63727d5273537

- hexas_CU1908_2026-12-24.csv [CU1908](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU1908.csv) downloaded 2026-12-24, 22263 rows, 2018-08-15 21:00:00 through 2019-08-15 14:55:00, 0 duplicate timestamps, SHA256 51a04576dd9fc46cafb453e44e200010a982a1bb9346974ef518ebae67f6d50c

- hexas_CU1909_2026-12-24.csv [CU1909](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU1909.csv) downloaded 2026-12-24, 22029 rows, 2018-09-17 21:00:00 through 2019-09-16 14:55:00, 0 duplicate timestamps, SHA256 89f8b1f50af0cfeb9f032a4dc6e635ba2c690a6121f7eb973d9c7a7834c7fbd0

- hexas_CU1910_2026-12-24.csv [CU1910](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU1910.csv) downloaded 2026-12-24, 22263 rows, 2018-10-15 21:00:00 through 2019-10-15 14:55:00, 0 duplicate timestamps, SHA256 aa026e89321eafe060f0f3fa52a96447ec32f1e733dc16ad92c3f23e72991979

- hexas_CU1911_2026-12-24.csv [CU1911](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU1911.csv) downloaded 2026-12-24, 22263 rows, 2018-11-15 21:00:00 through 2019-11-15 14:55:00, 0 duplicate timestamps, SHA256 88f4ca7fc13ff3c123080bcdbb9f663d134214f7f2d61303ae96ba319847b443

- hexas_CU1912_2026-12-24.csv [CU1912](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU1912.csv) downloaded 2026-12-24, 22170 rows, 2018-12-17 21:00:00 through 2019-12-16 14:55:00, 0 duplicate timestamps, SHA256 3bd4b64e420806033084de7767930036a891ca7d3f4f515055dadc41e93f0dfd

- hexas_CU2001_2026-12-24.csv [CU2001](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2001.csv) downloaded 2026-12-24, 22356 rows, 2019-01-15 21:00:00 through 2020-01-15 14:55:00, 0 duplicate timestamps, SHA256 62979890270e974e556cd26ee43401199b2b08d698092b2bb1d397c61c9137a5

- hexas_CU2002_2026-12-24.csv [CU2002](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2002.csv) downloaded 2026-12-24, 21783 rows, 2019-02-15 21:00:00 through 2020-02-17 14:55:00, 0 duplicate timestamps, SHA256 9435150fa41ae1470678f8c728ba30762a3c8d5ef7639f7f48c0211d8e23f57c

- hexas_CU2003_2026-12-24.csv [CU2003](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2003.csv) downloaded 2026-12-24, 20823 rows, 2019-03-15 21:00:00 through 2020-03-16 14:55:00, 0 duplicate timestamps, SHA256 08f0348316dd05f050e8cc5845c3653119a73256a56d121a426080619b8caedd

- hexas_CU2004_2026-12-24.csv [CU2004](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2004.csv) downloaded 2026-12-24, 19956 rows, 2019-04-15 21:00:00 through 2020-04-15 14:55:00, 0 duplicate timestamps, SHA256 65c1a1bd6667f6d2603f14acde5777436abeb1c36901d685186e852a04d53a7b

- hexas_CU2005_2026-12-24.csv [CU2005](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2005.csv) downloaded 2026-12-24, 19428 rows, 2019-05-15 21:00:00 through 2020-05-15 14:55:00, 0 duplicate timestamps, SHA256 f2b2fde52dd060df39695ffd3e288a65e3805f1151c4117abdbdd91e749c6670

- hexas_CU2006_2026-12-24.csv [CU2006](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2006.csv) downloaded 2026-12-24, 19383 rows, 2019-06-17 21:00:00 through 2020-06-15 14:55:00, 0 duplicate timestamps, SHA256 fca4c8efdacf6eebd3fcf889c110cbb5fffa432c7d1051411fe239c08ba1b375

- hexas_CU2007_2026-12-24.csv [CU2007](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2007.csv) downloaded 2026-12-24, 19335 rows, 2019-07-15 21:00:00 through 2020-07-15 14:55:00, 0 duplicate timestamps, SHA256 a28e466270cbec29df3e9992b00d96b3959b004cb069e66835d73ff0fb0fe5b0

- hexas_CU2008_2026-12-24.csv [CU2008](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2008.csv) downloaded 2026-12-24, 19335 rows, 2019-08-15 21:00:00 through 2020-08-17 14:55:00, 0 duplicate timestamps, SHA256 45f289c0218fe3fa6e93710552426a8616db5980e604157614b6b297e4ac5e68

- hexas_CU2009_2026-12-24.csv [CU2009](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2009.csv) downloaded 2026-12-24, 19383 rows, 2019-09-16 21:00:00 through 2020-09-15 14:55:00, 0 duplicate timestamps, SHA256 e289a8fe3648eff08345278eba2a201844d4a9ab0339bd4761b3ae662c5fe2b3

- hexas_CU2010_2026-12-24.csv [CU2010](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2010.csv) downloaded 2026-12-24, 19383 rows, 2019-10-15 21:00:00 through 2020-10-15 14:55:00, 0 duplicate timestamps, SHA256 046a2fe14dcb3429953ce33522a8ffcd9eead42bb0f18d91f966600ff62f8b65

- hexas_CU2011_2026-12-24.csv [CU2011](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2011.csv) downloaded 2026-12-24, 19290 rows, 2019-11-15 21:00:00 through 2020-11-16 14:55:00, 0 duplicate timestamps, SHA256 8e89ce58d9bd0d42d1febd730891606dd901b437c78e629b7a4cc3879bb54cae

- hexas_CU2012_2026-12-24.csv [CU2012](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2012.csv) downloaded 2026-12-24, 19290 rows, 2019-12-16 21:00:00 through 2020-12-15 14:55:00, 0 duplicate timestamps, SHA256 ab7eb51b86b3159a8a8e33ec121ecbaf804cba621c23892675086c67d4ef97c0

- hexas_CU2101_2026-12-24.csv [CU2101](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2101.csv) downloaded 2026-12-24, 19383 rows, 2020-01-15 21:00:00 through 2021-01-15 14:55:00, 0 duplicate timestamps, SHA256 eb3551408d15c4bb396271289722235a683e7cf1fd336f0f5be9a6fd323955f1

- hexas_CU2102_2026-12-24.csv [CU2102](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2102.csv) downloaded 2026-12-24, 19725 rows, 2020-02-18 09:00:00 through 2021-02-05 14:55:00, 0 duplicate timestamps, SHA256 8db3a010315542d5fb6d33e302115acce6b2e5cd1d95ee9179a7a36e868686d9

- hexas_CU2103_2026-12-24.csv [CU2103](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2103.csv) downloaded 2026-12-24, 20730 rows, 2020-03-17 09:00:00 through 2021-03-15 14:55:00, 0 duplicate timestamps, SHA256 05ed7b2d06bd9a1f11b5206d71c98290e9d2be14f18641f70f2d88290e3bbe28

- hexas_CU2104_2026-12-24.csv [CU2104](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2104.csv) downloaded 2026-12-24, 21783 rows, 2020-04-16 09:00:00 through 2021-04-15 14:55:00, 0 duplicate timestamps, SHA256 0397c09a1ea2ccb074018df7898eb6bcf17a629aa49cd22d93f00ae58c5e68fd

- hexas_CU2105_2026-12-24.csv [CU2105](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2105.csv) downloaded 2026-12-24, 22311 rows, 2020-05-15 21:00:00 through 2021-05-17 14:55:00, 0 duplicate timestamps, SHA256 5aa7fff6b6112c073d3802436a8c5693193cf1a721cb6d61cd4bf5524383ec27

- hexas_CU2106_2026-12-24.csv [CU2106](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2106.csv) downloaded 2026-12-24, 22170 rows, 2020-06-15 21:00:00 through 2021-06-15 14:55:00, 0 duplicate timestamps, SHA256 002591fdb8bca93e2b67dcff4f72ede4cdfbae678a489f3e54c14922dc748d4f

- hexas_CU2107_2026-12-24.csv [CU2107](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2107.csv) downloaded 2026-12-24, 22404 rows, 2020-07-15 21:00:00 through 2021-07-15 14:55:00, 0 duplicate timestamps, SHA256 8bf2f03d3fcf9d5abbd8b816047a533ef5c6428fba31507491bef31b25e312c4

- hexas_CU2108_2026-12-24.csv [CU2108](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2108.csv) downloaded 2026-12-24, 22311 rows, 2020-08-17 21:00:00 through 2021-08-16 14:55:00, 0 duplicate timestamps, SHA256 1eed35bcad575ce91b075cd47af9f108df16229a361c2b25c1983dd0ba73b4e8

- hexas_CU2109_2026-12-24.csv [CU2109](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2109.csv) downloaded 2026-12-24, 22404 rows, 2020-09-15 21:00:00 through 2021-09-15 14:55:00, 0 duplicate timestamps, SHA256 cdb4b3833f473cff696eb319e4dea4c25d5809b965eddd6b07e48266badc8b81

- hexas_CU2110_2026-12-24.csv [CU2110](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2110.csv) downloaded 2026-12-24, 22263 rows, 2020-10-15 21:00:00 through 2021-10-15 14:55:00, 0 duplicate timestamps, SHA256 27f95427e473cc29582f3c62b84f668ac3e20b0348baa8390053afb024afbefe

- hexas_CU2111_2026-12-24.csv [CU2111](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2111.csv) downloaded 2026-12-24, 22170 rows, 2020-11-16 21:00:00 through 2021-11-15 14:55:00, 0 duplicate timestamps, SHA256 29defe985bcb536af47c39856fdab3d5694ba88f15f5cf1d30d6c524391e932d

- hexas_CU2112_2026-12-24.csv [CU2112](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2112.csv) downloaded 2026-12-24, 22263 rows, 2020-12-15 21:00:00 through 2021-12-15 14:55:00, 0 duplicate timestamps, SHA256 2ba28d41bcda84f554949f9869209fe24858cf04ae1fb277a07e839073aa999c

- hexas_CU2201_2026-12-24.csv [CU2201](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2201.csv) downloaded 2026-12-24, 22263 rows, 2021-01-15 21:00:00 through 2022-01-17 14:55:00, 0 duplicate timestamps, SHA256 507b22d8dea30f84a92983613527462aff4e060d096f06f525eb0681ab4cb488

- hexas_CU2202_2026-12-24.csv [CU2202](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2202.csv) downloaded 2026-12-24, 22308 rows, 2021-02-05 21:00:00 through 2022-02-15 14:55:00, 0 duplicate timestamps, SHA256 ee6a84c877464664ecb0ab0648628cbea2cbe7ef22de594c750a75bfc09320a3

- hexas_CU2203_2026-12-24.csv [CU2203](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2203.csv) downloaded 2026-12-24, 22263 rows, 2021-03-15 21:00:00 through 2022-03-15 14:55:00, 0 duplicate timestamps, SHA256 429c102a8880c17b2427d24ce325faff18333bfe64e3008db91c2def07f64807

- hexas_CU2204_2026-12-24.csv [CU2204](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2204.csv) downloaded 2026-12-24, 22170 rows, 2021-04-15 21:00:00 through 2022-04-15 14:55:00, 0 duplicate timestamps, SHA256 80613d29c3f1c0965630596cb75e52de8a0576a6e03bc542ea9e922b2837f929

- hexas_CU2205_2026-12-24.csv [CU2205](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2205.csv) downloaded 2026-12-24, 22077 rows, 2021-05-17 21:00:00 through 2022-05-16 14:55:00, 0 duplicate timestamps, SHA256 e27f82856ab146b2b76b2b00e2c54e3d6576b40c01f565e5105bb3c115e8de36

- hexas_CU2206_2026-12-24.csv [CU2206](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2206.csv) downloaded 2026-12-24, 22170 rows, 2021-06-15 21:00:00 through 2022-06-15 14:55:00, 0 duplicate timestamps, SHA256 a52751170122f9fbfd3530e191dbfb0a156118c4960f7ee62d6642d291786339

- hexas_CU2207_2026-12-24.csv [CU2207](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2207.csv) downloaded 2026-12-24, 22170 rows, 2021-07-15 21:00:00 through 2022-07-15 14:55:00, 0 duplicate timestamps, SHA256 5cdf892642ff14950ccd2cbdbf2535476f828f597fc2aa33d9b37318e9cf87c2

- hexas_CU2208_2026-12-24.csv [CU2208](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2208.csv) downloaded 2026-12-24, 22077 rows, 2021-08-16 21:00:00 through 2022-08-15 14:55:00, 0 duplicate timestamps, SHA256 a0c7614a18efee2a74bcbf22e2060cc99d71f313fd398925aea4b5a8f3e4eb57

- hexas_CU2209_2026-12-24.csv [CU2209](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2209.csv) downloaded 2026-12-24, 22029 rows, 2021-09-15 21:00:00 through 2022-09-15 14:55:00, 0 duplicate timestamps, SHA256 49361fab66d593da492bf4f09b4e608141571ab4f75747c13073fdff37db1ac4

- hexas_CU2210_2026-12-24.csv [CU2210](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2210.csv) downloaded 2026-12-24, 22215 rows, 2021-10-18 09:00:00 through 2022-10-17 14:55:00, 0 duplicate timestamps, SHA256 6cb2e9fd89f42224446eaed67ea12bf7bc0de4b1f754f5a1c7ce6a2f054258db

- hexas_CU2211_2026-12-24.csv [CU2211](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2211.csv) downloaded 2026-12-24, 22263 rows, 2021-11-15 21:00:00 through 2022-11-15 14:55:00, 0 duplicate timestamps, SHA256 aa2c7b517a095953a372fb67485c514efd9b74a6dd2d86e2445e5e1746be6199

- hexas_CU2212_2026-12-24.csv [CU2212](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2212.csv) downloaded 2026-12-24, 22263 rows, 2021-12-15 21:00:00 through 2022-12-15 14:55:00, 0 duplicate timestamps, SHA256 383e35ee69a2b46ee545684e46e49f2da0d3695b2cfbf6704b5674ca0b1013bd

- hexas_CU2301_2026-12-24.csv [CU2301](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2301.csv) downloaded 2026-12-24, 22170 rows, 2022-01-17 21:00:00 through 2023-01-16 14:55:00, 0 duplicate timestamps, SHA256 ad587f9e06743c421c90ed614b220f4f69d6eb96257b22a4da6dc0b312ca25ff

- hexas_CU2303_2026-12-24.csv [CU2303](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2303.csv) downloaded 2026-12-24, 22263 rows, 2022-03-15 21:00:00 through 2023-03-15 14:55:00, 0 duplicate timestamps, SHA256 57b2baaf8acbad5ee1feca40e3ddb081ebc6ca3e64200f429f335fdc96774cad

- hexas_CU2304_2026-12-24.csv [CU2304](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2304.csv) downloaded 2026-12-24, 22308 rows, 2022-04-18 09:00:00 through 2023-04-17 14:55:00, 0 duplicate timestamps, SHA256 e9f07a834cb86a6ae60f1ed3972e2f132f2420ed0d22dd889a64905fa23fdc3a

- hexas_CU2305_2026-12-24.csv [CU2305](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2305.csv) downloaded 2026-12-24, 22263 rows, 2022-05-16 21:00:00 through 2023-05-15 14:55:00, 0 duplicate timestamps, SHA256 263f99b1db2d9399d72d41e6edc0628a95810ae52dec8bdb035b434d7815cf19

- hexas_CU2306_2026-12-24.csv [CU2306](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2306.csv) downloaded 2026-12-24, 22497 rows, 2022-06-15 21:00:00 through 2023-06-15 14:55:00, 0 duplicate timestamps, SHA256 8b1eadfcfe056c067cd0c8666c9385d81673bea3021d36e93893b484126b8ffe

- hexas_CU2307_2026-12-24.csv [CU2307](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2307.csv) downloaded 2026-12-24, 22215 rows, 2022-07-18 09:00:00 through 2023-07-17 14:55:00, 0 duplicate timestamps, SHA256 f0b8f31399bdd7670be68e29ce65a02e2a3e73941c3025f1d5204b85f3d71359

- hexas_CU2308_2026-12-24.csv [CU2308](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2308.csv) downloaded 2026-12-24, 22263 rows, 2022-08-15 21:00:00 through 2023-08-15 14:55:00, 0 duplicate timestamps, SHA256 1a04cbfba8eeb8dbd6c620ae6686738348b1afe1c04a1745d7ca18cd5d8a3385

- hexas_CU2309_2026-12-24.csv [CU2309](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2309.csv) downloaded 2026-12-24, 22404 rows, 2022-09-15 21:00:00 through 2023-09-15 14:55:00, 0 duplicate timestamps, SHA256 29c0fc4c90d80001b25044df4fdd06f3626a9a771325c90585699b91e00c2006

- hexas_CU2310_2026-12-24.csv [CU2310](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2310.csv) downloaded 2026-12-24, 22218 rows, 2022-10-17 21:00:00 through 2023-10-16 14:55:00, 0 duplicate timestamps, SHA256 cb3d1410929b9853d435cefbac5dc80ec606fbd424d3e7eb6654ebc111691d46

- hexas_CU2311_2026-12-24.csv [CU2311](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2311.csv) downloaded 2026-12-24, 22311 rows, 2022-11-15 21:00:00 through 2023-11-15 14:55:00, 0 duplicate timestamps, SHA256 5417797e3d6b6d44fbd4f4fa6031cc24157b954d48dbb95c775dca6dc0d10d2b

- hexas_CU2312_2026-12-24.csv [CU2312](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2312.csv) downloaded 2026-12-24, 22311 rows, 2022-12-15 21:00:00 through 2023-12-15 14:55:00, 0 duplicate timestamps, SHA256 8494b94391e019d94d5a763d81319be1419c7fab628e90d7175797c2cc8c9d9a

- hexas_CU2401_2026-12-24.csv [CU2401](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2401.csv) downloaded 2026-12-24, 22218 rows, 2023-01-16 21:00:00 through 2024-01-15 14:55:00, 0 duplicate timestamps, SHA256 384e620ee2d17e1350943b2f0045a2825fdfd975554d68986cab6299b9a64a95

- hexas_CU2402_2026-12-24.csv [CU2402](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2402.csv) downloaded 2026-12-24, 22404 rows, 2023-02-15 21:00:00 through 2024-02-19 14:55:00, 0 duplicate timestamps, SHA256 7e13d9e53bf840a94810725edcefeacd345515cb581cfe65507002fcd604b078

- hexas_CU2403_2026-12-24.csv [CU2403](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2403.csv) downloaded 2026-12-24, 22311 rows, 2023-03-15 21:00:00 through 2024-03-15 14:55:00, 0 duplicate timestamps, SHA256 2a7748eefa4a7653783cfd71b2727deed64c0fcc1ead557be1eb61588c7ca451

- hexas_CU2404_2026-12-24.csv [CU2404](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2404.csv) downloaded 2026-12-24, 22032 rows, 2023-04-17 21:00:00 through 2024-04-15 14:55:00, 0 duplicate timestamps, SHA256 2a84922af11e3c65ef6a69e5b7e7a3df770948b8ecae367929e22f0e83d9c5fd

- hexas_CU2405_2026-12-24.csv [CU2405](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2405.csv) downloaded 2026-12-24, 22071 rows, 2023-05-15 21:00:00 through 2024-05-15 14:55:00, 0 duplicate timestamps, SHA256 1494986de542a60bfed8c837aca723769a5306fca7e3af115891de192386b4e8

- hexas_CU2406_2026-12-24.csv [CU2406](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2406.csv) downloaded 2026-12-24, 21937 rows, 2023-06-15 21:00:00 through 2024-06-17 14:55:00, 0 duplicate timestamps, SHA256 b0f1d4c89e258a4058cdf0dd921581375e41da08a8f09137759bd21eaf91e97b

- hexas_CU2407_2026-12-24.csv [CU2407](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2407.csv) downloaded 2026-12-24, 21930 rows, 2023-07-17 21:00:00 through 2024-07-15 14:55:00, 0 duplicate timestamps, SHA256 9686010a6312910ba2dbace262a450c6647741c7ec2fc1933455fbfd98e8b955

- hexas_CU2408_2026-12-24.csv [CU2408](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2408.csv) downloaded 2026-12-24, 22112 rows, 2023-08-15 21:00:00 through 2024-08-15 14:55:00, 0 duplicate timestamps, SHA256 e235e251e75bbf881cd3d3dfdaa934e1d0504d476d7695b93fdce65643f8d51c

- hexas_CU2409_2026-12-24.csv [CU2409](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2409.csv) downloaded 2026-12-24, 21961 rows, 2023-09-18 09:00:00 through 2024-09-18 14:45:00, 0 duplicate timestamps, SHA256 2bff696d999ea6a935081ca1affbdbd67d3d06a283e22814157da6227a733f90

- hexas_CU2410_2026-12-24.csv [CU2410](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2410.csv) downloaded 2026-12-24, 21958 rows, 2023-10-16 21:00:00 through 2024-10-15 14:45:00, 0 duplicate timestamps, SHA256 93f865aec9c77b5ae9be70875e55386253539d3ef2afb8466c63ef03b9a27bc0

- hexas_CU2411_2026-12-24.csv [CU2411](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2411.csv) downloaded 2026-12-24, 21856 rows, 2023-11-15 21:00:00 through 2024-11-15 14:55:00, 0 duplicate timestamps, SHA256 8c499ba3b295d6e7d822e2da395fbda30421a196dc17697f83913fee2c8aefcd

- hexas_CU2412_2026-12-24.csv [CU2412](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2412.csv) downloaded 2026-12-24, 21743 rows, 2023-12-18 09:00:00 through 2024-12-16 14:55:00, 0 duplicate timestamps, SHA256 47dab2e40f4a86a577466b329246811a65e2dfa855e1113e5ffb68f1ae793759

- hexas_CU2501_2026-12-24.csv [CU2501](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2501.csv) downloaded 2026-12-24, 21575 rows, 2024-01-15 21:00:00 through 2025-01-15 14:55:00, 0 duplicate timestamps, SHA256 1eebf6edf6e80d4fbf9889026db7213e226145569bd68c563c5b9e73597bcdde

- hexas_CU2502_2026-12-24.csv [CU2502](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2502.csv) downloaded 2026-12-24, 19906 rows, 2024-02-19 21:00:00 through 2025-02-17 14:55:00, 0 duplicate timestamps, SHA256 aebda45dcf469a4d7838f2c191a0acd8b582075788bd4e2a7951d74849447a9e

- hexas_CU2503_2026-12-24.csv [CU2503](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2503.csv) downloaded 2026-12-24, 19406 rows, 2024-03-18 09:00:00 through 2025-03-17 14:55:00, 0 duplicate timestamps, SHA256 cd05cb2640b9de37aebb2c85ff34e955c4a0444d9b0eeb22bbff02ce662a37cc

- hexas_CU2504_2026-12-24.csv [CU2504](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2504.csv) downloaded 2026-12-24, 17107 rows, 2024-04-15 21:00:00 through 2025-04-15 14:55:00, 0 duplicate timestamps, SHA256 819d8c731b7967a5747a3988f816ef86327481149c950bc9655a92f7b7143ec2

- hexas_CU2505_2026-12-24.csv [CU2505](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2505.csv) downloaded 2026-12-24, 17817 rows, 2024-05-15 21:45:00 through 2025-05-15 14:55:00, 0 duplicate timestamps, SHA256 249cbfaa107011efd68b4678b1443f73b5654be05b4d6d2cde94ab70d2d4c98a

- hexas_CU2506_2026-12-24.csv [CU2506](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2506.csv) downloaded 2026-12-24, 15846 rows, 2024-06-17 21:05:00 through 2025-06-16 14:55:00, 0 duplicate timestamps, SHA256 9d0cd26c852f450da423815e89dda58a2eb1a478f3ddd8151de6c50379770ccf

- hexas_CU2507_2026-12-24.csv [CU2507](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2507.csv) downloaded 2026-12-24, 13825 rows, 2024-07-15 23:30:00 through 2025-06-30 23:55:00, 0 duplicate timestamps, SHA256 f56f84793d74c75303035234787c94e1099155e39d199838450826e14b36f36f

- hexas_CU2508_2026-12-24.csv [CU2508](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2508.csv) downloaded 2026-12-24, 12138 rows, 2024-08-15 21:05:00 through 2025-06-30 23:55:00, 0 duplicate timestamps, SHA256 77329495d305ba193d74de54f0871ceadd919183305132e7155ed2bae7ddb25a

- hexas_CU2302_2026-12-24.csv [CU2302](https://raw.githubusercontent.com/Freddy-Hexas/china-futures-5min-2015-2025/1a402721d639432875504a343e2b9ffe9508cd36/5min/SHFE/CU/CU2302.csv) downloaded 2026-12-24, 22263 rows, 2022-02-15 21:00:00 through 2023-02-15 14:55:00, 0 duplicate timestamps, SHA256 5012373750adcb0f6a0edd6bb57a1638f43c7bc0702444ee9e081bb648e328af
