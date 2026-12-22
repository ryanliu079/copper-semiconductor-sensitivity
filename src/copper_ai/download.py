"""Download raw series into data/raw/ unchanged. Existing files are never overwritten.

The only module allowed to make network calls. Sources (AGENTS.md section 3):
- SHFE: official yearly zips (all contracts), plus official daily files for
  sessions after the current-year zip ends
- FRED: SP500, NASDAQSOX, DTWEXBGS, DGS10 (read with na_values=".")
- yfinance: SMH, SOXX, CPER (raw and adjusted closes, dividends, splits)
- AKShare/Sina: CSI 300 (sh000300)

Each function returns (path, source_url) pairs for the files it fetched. Files already
saved today are skipped, so an interrupted download can be resumed. download_all logs
its files in MANIFEST.md.
"""
import datetime as dt
import json
import time
from pathlib import Path
from urllib.parse import urljoin

import requests

from copper_ai.manifest import log_manifest
from copper_ai.paths import DATA_RAW, START_DOWNLOAD

FRED_SERIES = ["SP500", "NASDAQSOX", "DTWEXBGS", "DGS10"]
ETFS = ["SMH", "SOXX", "CPER"]
SHFE_INDEX = "https://www.shfe.com.cn/reports/tradedata/datadownload/download.json"
SHFE_DAILY = "https://www.shfe.com.cn/data/tradedata/future/dailydata/kx{:%Y%m%d}.dat"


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


def _have(name: str) -> bool:
    """True if today's copy is already saved, so an interrupted download can resume."""
    return (DATA_RAW / name).exists()


def _save(name: str, content: bytes) -> Path:
    path = DATA_RAW / name
    with open(path, "xb") as f:  # "x": refuse to overwrite raw data
        f.write(content)
    return path


def download_fred(series: str) -> list[tuple[Path, str]]:
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}&cosd={START_DOWNLOAD}"
    if _have(f"fred_{series}_{_today()}.csv"):
        return []
    body = _get(url)
    if not body.startswith(b"observation_date"):
        raise ValueError(f"{series}: response is not a FRED CSV")
    return [(_save(f"fred_{series}_{_today()}.csv", body), url)]


def download_etfs(tickers: list[str]) -> list[tuple[Path, str]]:
    import yfinance as yf

    out = []
    for t in tickers:
        if _have(f"yahoo_{t}_{_today()}.csv"):
            continue
        df = yf.Ticker(t).history(start=START_DOWNLOAD, interval="1d", auto_adjust=False, actions=True)
        if df.empty:
            raise ValueError(f"{t}: empty response")
        path = _save(f"yahoo_{t}_{_today()}.csv", df.to_csv().encode())
        out.append((path, f"https://finance.yahoo.com/quote/{t}/history/"))
    return out


def download_csi300() -> list[tuple[Path, str]]:
    import akshare as ak

    if _have(f"sina_sh000300_{_today()}.csv"):
        return []
    df = ak.index_zh_daily_sina(symbol="sh000300")  # full history, unfiltered
    if df.empty:
        raise ValueError("CSI 300: empty response")
    path = _save(f"sina_sh000300_{_today()}.csv", df.to_csv(index=False).encode())
    return [(path, "https://finance.sina.com.cn/realstock/company/sh000300/nc.shtml (AKShare)")]


def download_shfe_years(first: int = 2017) -> list[tuple[Path, str]]:
    index = json.loads(_get(SHFE_INDEX))["data"]
    out = []
    for item in index["historicalData"] + index["latestData"]:
        if item["type"] != "1" or int(item["year"]) < first:
            continue  # type 1 = futures, 2 = options
        url = urljoin(SHFE_INDEX, item["url"])
        if not url.startswith("https://www.shfe.com.cn/"):
            raise ValueError(f"unexpected host: {url}")
        if _have(f"shfe_futures_{item['year']}_{_today()}.zip"):
            continue
        body = _get(url)
        if not body.startswith(b"PK"):
            raise ValueError(f"{url}: not a zip")
        out.append((_save(f"shfe_futures_{item['year']}_{_today()}.zip", body), url))
        time.sleep(1)
    return out


def download_shfe_daily(start: dt.date, end: dt.date) -> list[tuple[Path, str]]:
    """Official daily files for weekdays in [start, end]; 404 means no session."""
    out = []
    for n in range((end - start).days + 1):
        day = start + dt.timedelta(n)
        if day.weekday() >= 5:
            continue
        if _have(f"shfe_daily_{day:%Y%m%d}_{_today()}.json"):
            continue
        url = SHFE_DAILY.format(day)
        body = _get(url, missing_ok=True)
        time.sleep(0.5)
        if body is None:
            continue
        if "o_curinstrument" not in json.loads(body):
            raise ValueError(f"{url}: unexpected content")
        out.append((_save(f"shfe_daily_{day:%Y%m%d}_{_today()}.json", body), url))
    return out


def download_all() -> list[tuple[Path, str]]:
    """Fetch every series and log new files in MANIFEST.md. Raw data is never replaced."""
    out = []
    for s in FRED_SERIES:
        out += download_fred(s)
    out += download_etfs(ETFS) + download_csi300() + download_shfe_years()
    # The current-year zip stops at a month end, so overlap it with recent daily files.
    # clean.load_shfe drops the overlap. Stop at yesterday: today's file may be incomplete.
    today = dt.date.today()
    out += download_shfe_daily(today - dt.timedelta(45), today - dt.timedelta(1))
    log_manifest(out)
    return out
