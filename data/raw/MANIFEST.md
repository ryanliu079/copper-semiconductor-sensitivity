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
