"""Read raw SHFE files into one contract-level table. No network calls."""
import io
import json
import re
import warnings
import zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

from copper_ai.paths import DATA_RAW

PRODUCTS = ("cu", "zn", "al", "au")
COLS = {"合约": "contract", "日期": "date", "交易日期": "date", "前收盘": "prev_close",
        "收盘价": "close", "结算价": "settle", "成交量": "volume", "持仓量": "open_interest"}
REQUIRED = {"fred_SP500", "fred_NASDAQSOX", "fred_DTWEXBGS", "fred_DGS10", "yahoo_SMH", "sina_sh000300"}
NUMERIC = ["prev_close", "close", "settle", "volume", "open_interest"]


def _contract_pattern(products: tuple[str, ...]) -> re.Pattern:
    return re.compile(rf"^({'|'.join(products)})\d{{4}}$")


def _read_workbook(job: tuple[str, str, tuple[str, ...]]) -> pd.DataFrame:
    """One workbook inside a yearly zip. The contract code is only on its first row in old files."""
    zip_path, member, products = job
    with zipfile.ZipFile(zip_path) as z:
        body = z.read(member)
    engine = "xlrd" if member.lower().endswith(".xls") else "openpyxl"
    out = []
    for sheet in pd.read_excel(io.BytesIO(body), header=None, sheet_name=None, engine=engine).values():
        if sheet.empty:
            continue
        head = sheet.index[(sheet.head(10).astype(str).apply(lambda c: c.str.strip()) == "合约").any(axis=1)
                           .reindex(sheet.index, fill_value=False)]
        if len(head) == 0:
            raise ValueError(f"{zip_path}:{member}: no header row")
        names = sheet.loc[head[0]].astype(str).str.strip().map(COLS)
        df = sheet.loc[head[0] + 1:, names.notna()].copy()
        df.columns = names.dropna().tolist()
        df["contract"] = df["contract"].ffill().astype(str).str.strip().str.lower()
        df = df[df["contract"].str.match(_contract_pattern(products))]
        df["date"] = pd.to_datetime(df["date"].astype(str).str.strip().str.replace(r"\.0$", "", regex=True),
                                    format="%Y%m%d", errors="coerce")
        out.append(df.dropna(subset=["date"]).assign(source=Path(zip_path).name))
    return pd.concat(out)


def _read_daily(path: Path, products: tuple[str, ...] = PRODUCTS) -> pd.DataFrame:
    rows, pattern = [], _contract_pattern(products)
    for r in json.loads(path.read_bytes())["o_curinstrument"]:
        product = r["PRODUCTID"].strip().removesuffix("_f")
        contract = product + str(r["DELIVERYMONTH"]).strip()
        if pattern.match(contract):
            # daily files carry no previous close, so prev_close stays missing
            rows.append({"contract": contract, "close": r["CLOSEPRICE"], "settle": r["SETTLEMENTPRICE"],
                         "volume": r["VOLUME"], "open_interest": r["OPENINTEREST"]})
    day = pd.to_datetime(path.name.split("_")[2], format="%Y%m%d")
    return pd.DataFrame(rows).assign(date=day, source=path.name)


def vintage(raw: Path = DATA_RAW) -> str:
    """Newest download date with every required file, so one run never mixes downloads.

    File names end in _<download date>. A newer but incomplete download is ignored with a warning.
    """
    names: dict[str, set[str]] = {}
    for p in raw.glob("*_????-??-??.*"):
        name, day = p.stem.rsplit("_", 1)
        names.setdefault(day, set()).add(name)
    for day in sorted(names, reverse=True):
        # The current year's zip may not exist yet in January. This checks names only,
        # so it does not catch missing daily files or a truncated file.
        years = {f"shfe_futures_{y}" for y in range(2017, int(day[:4]))}
        missing = (REQUIRED | years) - names[day]
        if not missing:
            return day
        warnings.warn(f"ignoring incomplete download of {day}: missing {sorted(missing)}")
    raise FileNotFoundError(f"no complete download in {raw}")


def load_shfe(raw: Path = DATA_RAW, products: tuple[str, ...] = PRODUCTS) -> pd.DataFrame:
    """The given products (default CU, ZN, AL, AU) by contract and date. Duplicates are kept so callers can check them."""
    jobs, day = [], vintage(raw)
    for path in sorted(raw.glob(f"shfe_futures_*_{day}.zip")):
        with zipfile.ZipFile(path) as z:
            jobs += [(str(path), n, products) for n in z.namelist() if n.lower().endswith((".xls", ".xlsx"))]
    with ProcessPoolExecutor(max_workers=4) as pool:
        frames = list(pool.map(_read_workbook, jobs))
    covered = max(f["date"].max() for f in frames)  # yearly files win where both exist
    frames += [d for p in sorted(raw.glob(f"shfe_daily_*_{day}.json")) if (d := _read_daily(p, products))["date"].max() > covered]
    df = pd.concat(frames, ignore_index=True)
    for c in NUMERIC:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    return df.sort_values(["contract", "date"], ignore_index=True)
