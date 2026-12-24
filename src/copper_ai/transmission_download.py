"""Archive the public Syncster one-minute files verbatim, once per date."""

from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
import hashlib

import pandas as pd
import requests

RAW = Path(__file__).resolve().parents[2] / "data/raw"
BASE = "https://huggingface.co/datasets/syncster-data/historical-market-data/resolve/main/data/stocks/1m"
SYMBOLS = ("SMH", "SPY", "CPER", "SOXX")


def archive(symbol):
    url = f"{BASE}/{symbol[0]}/{symbol}.parquet"
    path = RAW / f"syncster_{symbol}_{date.today()}.parquet"
    if not path.exists():
        response = requests.get(url, timeout=120)
        response.raise_for_status()
        with path.open("xb") as out:
            out.write(response.content)
    df = pd.read_parquet(path, columns=["ts"])
    return (
        f"- {path.name} [{symbol}]({url}) downloaded {date.today()}, {len(df)} rows, "
        f"{df.ts.min()} through {df.ts.max()}, {df.ts.duplicated().sum()} duplicate timestamps, "
        f"SHA256 {hashlib.sha256(path.read_bytes()).hexdigest()}\n"
    )


def get_etfs():
    manifest = RAW / "MANIFEST.md"
    with ThreadPoolExecutor(4) as pool:
        jobs = [pool.submit(archive, s) for s in SYMBOLS]
        for job in jobs:
            line = job.result()
            if line not in manifest.read_text():
                with manifest.open("a") as f:
                    f.write("\n" + line)
            print(line, flush=True)


REPO = "Freddy-Hexas/china-futures-5min-2015-2025"
REV = "1a402721d639432875504a343e2b9ffe9508cd36"


def copper(symbol):
    url = f"https://raw.githubusercontent.com/{REPO}/{REV}/5min/SHFE/CU/{symbol}.csv"
    path = RAW / f"hexas_{symbol}_{date.today()}.csv"
    if not path.exists():
        res = requests.get(url, timeout=60)
        res.raise_for_status()
        with path.open("xb") as f:
            f.write(res.content)
    return path, url


def record_copper(symbol):
    path, url = copper(symbol)
    ts = pd.read_csv(path, usecols=["datetime"]).datetime
    return (
        f"- {path.name} [{symbol}]({url}) downloaded {date.today()}, {len(ts)} rows, "
        f"{ts.min()} through {ts.max()}, {ts.duplicated().sum()} duplicate timestamps, "
        f"SHA256 {hashlib.sha256(path.read_bytes()).hexdigest()}\n"
    )


def get_copper():
    from copper_ai.panel import load_contracts
    from copper_ai.futures import select_contracts

    df = load_contracts()
    names = (
        select_contracts(df[df.contract.str.startswith("cu")])
        .loc["2018":"2025-06"]
        .str.upper()
        .unique()
    )
    manifest = RAW / "MANIFEST.md"
    with ThreadPoolExecutor(6) as pool:
        jobs = [pool.submit(record_copper, s) for s in sorted(set(names) | {"CU2302"})]
        for job in jobs:
            try:
                line = job.result()
                if line not in manifest.read_text():
                    with manifest.open("a") as f:
                        f.write("\n" + line)
            except Exception as e:
                raise RuntimeError("Download failed") from e


if __name__ == "__main__":
    get_etfs()
    get_copper()
