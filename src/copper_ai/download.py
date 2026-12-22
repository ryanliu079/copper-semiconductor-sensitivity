"""Download raw series into data/raw/<date>/ unchanged. Existing files are never overwritten.

A run that is interrupted can be restarted on the same day: files already saved are kept.
The analysis ignores a dated folder until download_all marks it COMPLETE.

The only module allowed to make network calls. Sources (AGENTS.md section 3):
- SHFE: official yearly zips (all contracts), plus official daily files for
  sessions after the current-year zip ends
- FRED: SP500, NASDAQSOX, DTWEXBGS, DGS10 (read with na_values=".")
- yfinance: SMH, SOXX, CPER (raw and adjusted closes, dividends, splits)
- AKShare/Sina: CSI 300 (sh000300)

Each function returns (path, source_url) pairs for MANIFEST.md.
"""
import datetime as dt
import functools
import json
import os
import tempfile
import time
from pathlib import Path
from urllib.parse import urljoin

import pandas as pd
import requests

from copper_ai import clean, snapshot
from copper_ai.paths import DATA_RAW, START_DOWNLOAD

FRED_SERIES = ["SP500", "NASDAQSOX", "DTWEXBGS", "DGS10"]
ETFS = ["SMH", "SOXX", "CPER"]
SHFE_INDEX = "https://www.shfe.com.cn/reports/tradedata/datadownload/download.json"
SHFE_DAILY = "https://www.shfe.com.cn/data/tradedata/future/dailydata/kx{:%Y%m%d}.dat"


@functools.cache  # one date per run, even if it crosses midnight
def _today() -> str:
    return dt.date.today().isoformat()


def _get(url: str, tries: int = 4, missing_ok: bool = False) -> bytes | None:
    for i in range(tries):
        try:
            r = requests.get(url, timeout=120)
            if missing_ok and r.status_code == 404:
                return None
            r.raise_for_status()
            return r.content
        except requests.RequestException:
            if i == tries - 1:
                raise
            time.sleep(2 ** (i + 1))


def _save(name: str, content: bytes, url: str) -> Path:
    folder = DATA_RAW / Path(name).stem[-10:]
    folder.mkdir(exist_ok=True)
    path = folder / name
    with tempfile.TemporaryDirectory(dir=folder, prefix=".") as tmp:
        part = Path(tmp) / name
        part.write_bytes(content)
        cells = snapshot.describe(part)  # an unreadable file never becomes raw data
        os.link(part, path)  # the whole file or nothing; refuses to overwrite
    snapshot.record(DATA_RAW, path, url, cells)
    return path


def _have(name: str, url: str) -> bool:
    """True if today's copy is already saved. Logs it if the last run stopped before doing so."""
    path = DATA_RAW / Path(name).stem[-10:] / name
    if path.exists() and not snapshot.is_logged(DATA_RAW, path):
        snapshot.record(DATA_RAW, path, url)
    return path.exists()


def download_fred(series: str) -> list[tuple[Path, str]]:
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}&cosd={START_DOWNLOAD}"
    if _have(f"fred_{series}_{_today()}.csv", url):
        return []
    body = _get(url)
    if not body.startswith(b"observation_date"):
        raise ValueError(f"{series}: response is not a FRED CSV")
    return [(_save(f"fred_{series}_{_today()}.csv", body, url), url)]


def download_etfs(tickers: list[str]) -> list[tuple[Path, str]]:
    import yfinance as yf

    out = []
    for t in tickers:
        url = f"https://finance.yahoo.com/quote/{t}/history/"
        if _have(f"yahoo_{t}_{_today()}.csv", url):
            continue
        df = yf.Ticker(t).history(start=START_DOWNLOAD, interval="1d", auto_adjust=False, actions=True)
        if df.empty:
            raise ValueError(f"{t}: empty response")
        path = _save(f"yahoo_{t}_{_today()}.csv", df.to_csv().encode(), url)
        out.append((path, url))
    return out


def download_csi300() -> list[tuple[Path, str]]:
    import akshare as ak

    url = "https://finance.sina.com.cn/realstock/company/sh000300/nc.shtml"
    if _have(f"sina_sh000300_{_today()}.csv", url):
        return []
    df = ak.index_zh_daily_sina(symbol="sh000300")  # full history, unfiltered
    if df.empty:
        raise ValueError("CSI 300: empty response")
    path = _save(f"sina_sh000300_{_today()}.csv", df.to_csv(index=False).encode(), url)
    return [(path, url)]


def download_shfe_years(first: int = 2017) -> list[tuple[Path, str]]:
    index = json.loads(_get(SHFE_INDEX))["data"]
    out = []
    for item in index["historicalData"] + index["latestData"]:
        if item["type"] != "1" or int(item["year"]) < first:
            continue  # type 1 = futures, 2 = options
        url = urljoin(SHFE_INDEX, item["url"])
        if not url.startswith("https://www.shfe.com.cn/"):
            raise ValueError(f"unexpected host: {url}")
        if _have(f"shfe_futures_{item['year']}_{_today()}.zip", url):
            continue
        body = _get(url)
        if not body.startswith(b"PK"):
            raise ValueError(f"{url}: not a zip")
        out.append((_save(f"shfe_futures_{item['year']}_{_today()}.zip", body, url), url))
        time.sleep(1)
    return out


def download_shfe_daily(start: dt.date, end: dt.date) -> list[tuple[Path, str]]:
    """Official daily files for weekdays in [start, end]; 404 means no session."""
    out = []
    for n in range((end - start).days + 1):
        day = start + dt.timedelta(n)
        if day.weekday() >= 5:
            continue
        url = SHFE_DAILY.format(day)
        if _have(f"shfe_daily_{day:%Y%m%d}_{_today()}.json", url):
            continue
        body = _get(url, missing_ok=True)
        time.sleep(0.5)
        if body is None:
            continue
        if "o_curinstrument" not in json.loads(body):
            raise ValueError(f"{url}: unexpected content")
        out.append((_save(f"shfe_daily_{day:%Y%m%d}_{_today()}.json", body, url), url))
    return out


def download_all() -> list[tuple[Path, str]]:
    """Fetch every series, check nothing is missing, then mark today's folder COMPLETE."""
    folder = DATA_RAW / _today()
    if (folder / "COMPLETE").is_file():
        return []
    out = []
    for s in FRED_SERIES:
        out += download_fred(s)
    out += download_etfs(ETFS) + download_csi300() + download_shfe_years()
    # The current-year zip stops at a month end, so overlap it with recent daily files.
    # clean.load_shfe drops the overlap. Stop at yesterday: today's file may be incomplete.
    today = dt.date.fromisoformat(_today())
    start, end = today - dt.timedelta(45), today - dt.timedelta(1)
    out += download_shfe_daily(start, end)
    _check_series(folder)
    _check_shfe(folder, end)
    (DATA_RAW / _today() / "COMPLETE").touch()
    return out


def _check_series(folder: Path) -> None:
    """Recheck even files saved on earlier attempts before activating the batch."""
    names = [f"fred_{code}" for code in FRED_SERIES] + [f"yahoo_{code}" for code in ETFS] + ["sina_sh000300"]
    series = {}
    for name in names:
        path = folder / f"{name}_{folder.name}.csv"
        series[name] = snapshot.read_csv(path).set_index("date")
    sessions = series["fred_SP500"]["SP500"].dropna().index
    if not sessions.equals(series["fred_NASDAQSOX"]["NASDAQSOX"].dropna().index):
        raise ValueError("US index sessions differ")
    for ticker in ETFS:
        etf = series[f"yahoo_{ticker}"].reindex(sessions)
        if etf[["Close", "Adj Close"]].isna().any().any():
            raise ValueError(f"{ticker} missing a close on an S&P 500 session")


def _check_shfe(folder: Path, end: dt.date) -> None:
    """Check the actual archive and daily coverage used by the panel, including the current year."""
    csi = pd.to_datetime(pd.read_csv(next(folder.glob("sina_sh000300_*.csv")))["date"])
    expected = pd.DatetimeIndex(csi[csi.between(pd.Timestamp(START_DOWNLOAD), pd.Timestamp(end))])
    for year in range(2017, end.year):
        if not any(folder.glob(f"shfe_futures_{year}_*.zip")):
            raise ValueError(f"Missing SHFE archive for {year}")
    if expected.empty or not any(folder.glob("shfe_futures_*.zip")):
        raise ValueError("Missing SHFE archives or CSI calendar")
    contracts = clean.load_shfe(folder)
    if contracts.duplicated(["contract", "date"]).any():
        raise ValueError("Duplicate SHFE contract days")
    for product in clean.PRODUCTS:
        dates = contracts.loc[contracts.contract.str.startswith(product), "date"]
        missing = expected.difference(dates)
        if len(missing):
            raise ValueError(f"SHFE {product} missing {len(missing)} sessions starting {missing[0]:%Y%m%d}")
