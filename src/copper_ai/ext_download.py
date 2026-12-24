"""Download the extra series for docs/EXTENSION_SPEC.md into data/raw/extension/<date>/ unchanged.

Kept apart from the original archive, so nothing the main analysis reads can change. The
folder is used only once it holds a COMPLETE marker. An interrupted run resumes on the same day.
"""
import datetime as dt
import re
import time
from pathlib import Path

import pandas as pd

from copper_ai.download import _get
from copper_ai.paths import DATA_RAW

RAW_EXT = DATA_RAW / "extension"
RAW_FX = DATA_RAW / "extension_fx"  # added after the extension snapshot was reviewed, so kept apart from it
FX = ["DEXCHUS"]  # yuan per US dollar, New York noon buying rate
FRED = ["NASDAQCOM", "NASDAQ100", "DCOILWTICO", "DHHNGSP", "PCOPPUSDM", "PZINCUSDM", "PALUMUSDM",
        "PLEADUSDM", "PNICKUSDM", "PTINUSDM", "CPIAUCSL"]
YAHOO = ["XLI", "PAVE", "XLB", "IYT", "RSP", "XME", "TTF=F"]
YAHOO_LONG = ["^SOX", "^IXIC", "^NDX", "^GSPC"]  # from 1990, for the long-run tests
SINA = ["sz399995", "sz399393", "sz399233"]  # infrastructure engineering, property, manufacturing
STOCKS_99 = {"cu": "铜", "zn": "锌", "al": "铝"}
MACRO = ["macro_china_pmi", "macro_china_industrial_value_added", "macro_china_ppi"]
LME = {"cu": "Cu", "zn": "Zn", "al": "Al"}
LME_URL = "https://www.westmetall.com/en/markdaten.php?action=table&field=LME_{}_cash&year={}"


def _describe(path: Path, name: str) -> str:
    """Manifest cells: rows | first | last | duplicates | note."""
    if path.suffix == ".html":
        dates = pd.Series(parse_lme(path.read_text(encoding="utf-8", errors="replace")).index)
        note = "cash, 3-month and stock"
    else:
        frame = pd.read_csv(path, na_values=".")
        raw = frame.iloc[:, 0].astype(str)
        month = raw.str.extract(r"(\d{4})年(\d{1,2})月")
        dates = (pd.to_datetime(month[0] + "-" + month[1] + "-01") if month[0].notna().all()
                 else pd.to_datetime(raw.str[:10]))
        note = f"{int(frame.iloc[:, 1].isna().sum())} blank" if name.startswith("fred") else ""
    if dates.empty:
        raise ValueError(f"{name}: no rows")
    return f"{len(dates)} | {dates.min().date()} | {dates.max().date()} | {dates.duplicated().sum()} | {note}"


def parse_lme(html: str) -> pd.DataFrame:
    """Westmetall yearly table: cash and 3-month settlement (USD/t) and LME stock (t) by date."""
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))
    num = r"([\d,]+(?:\.\d+)?|-)"
    rows = re.findall(rf"(\d{{2}}\. [A-Z][a-z]+ \d{{4}}) {num} {num} {num}", text)
    out = pd.DataFrame(rows, columns=["date", "cash", "three_month", "stock"])
    out["date"] = pd.to_datetime(out["date"], format="%d. %B %Y")
    for c in ["cash", "three_month", "stock"]:
        out[c] = pd.to_numeric(out[c].str.replace(",", ""), errors="coerce")
    return out.set_index("date").sort_index()


def _save(folder: Path, name: str, url: str, fetch) -> None:
    path = folder / name
    if path.exists():
        return
    part = folder / f".{name}"
    part.write_bytes(fetch())
    cells = _describe(part, name)
    part.rename(path)
    with (DATA_RAW / "MANIFEST.md").open("a", encoding="utf-8") as log:
        log.write(f"| `{path.relative_to(DATA_RAW)}` | {url} | {folder.name} | Claude | {cells} |\n")


def _yahoo(ticker: str, start: str) -> bytes:
    import yfinance as yf

    df = yf.Ticker(ticker).history(start=start, interval="1d", auto_adjust=False, actions=True)
    if df.empty:
        raise ValueError(f"{ticker}: empty response")
    return df.to_csv().encode()


def _ak(function: str, **kwargs) -> bytes:
    import akshare as ak

    df = getattr(ak, function)(**kwargs)
    if df.empty:
        raise ValueError(f"{function}: empty response")
    return df.to_csv(index=False).encode()


def download_all(today: str | None = None) -> Path:
    today = today or dt.date.today().isoformat()
    folder = RAW_EXT / today
    if (folder / "COMPLETE").is_file():
        return folder
    folder.mkdir(parents=True, exist_ok=True)
    for s in FRED:
        url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}&cosd=1990-01-01"
        _save(folder, f"fred_{s}_{today}.csv", url, lambda: _get(url))
    for tickers, start in ((YAHOO, "2017-12-01"), (YAHOO_LONG, "1990-01-01")):
        for t in tickers:
            safe = t.replace("^", "idx").replace("=", "")
            _save(folder, f"yahoo_{safe}_{today}.csv", f"https://finance.yahoo.com/quote/{t}/history/",
                  lambda: _yahoo(t, start))
    for s in SINA:
        _save(folder, f"sina_{s}_{today}.csv", f"AKShare `index_zh_daily_sina('{s}')`",
              lambda: _ak("index_zh_daily_sina", symbol=s))
    for m, name in STOCKS_99.items():
        _save(folder, f"shfestock_{m}_{today}.csv", f"AKShare `futures_inventory_99('{name}')`",
              lambda: _ak("futures_inventory_99", symbol=name))
    for f in MACRO:
        _save(folder, f"{f}_{today}.csv", f"AKShare `{f}()`", lambda: _ak(f))
    for m, code in LME.items():
        for year in range(2017, int(today[:4]) + 1):
            url = LME_URL.format(code, year)
            def page():
                time.sleep(1)
                return _get(url)
            _save(folder, f"westmetall_{m}_{year}_{today}.html", url, page)
    (folder / "COMPLETE").touch()
    return folder


def download_fx(today: str | None = None) -> Path:
    """The yuan series for the exploratory zinc decomposition (X7), in its own dated folder."""
    today = today or dt.date.today().isoformat()
    folder = RAW_FX / today
    if (folder / "COMPLETE").is_file():
        return folder
    folder.mkdir(parents=True, exist_ok=True)
    for s in FX:
        url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}&cosd=1990-01-01"
        _save(folder, f"fred_{s}_{today}.csv", url, lambda: _get(url))
    (folder / "COMPLETE").touch()
    return folder


def latest_fx() -> Path:
    done = sorted(RAW_FX.glob("????-??-??/COMPLETE"))
    if not done:
        raise FileNotFoundError("no completed yuan download; run scripts/run_extensions.py --download")
    return done[-1].parent


def latest() -> Path:
    done = sorted(RAW_EXT.glob("????-??-??/COMPLETE"))
    if not done:
        raise FileNotFoundError("no completed extension download; run scripts/run_extensions.py --download")
    return done[-1].parent


if __name__ == "__main__":
    print(download_all())
