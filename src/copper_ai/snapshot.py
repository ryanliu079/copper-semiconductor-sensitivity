"""Keep the original flat raw archive and each later download in its own dated folder."""
import os
from datetime import date
from pathlib import Path

import numpy as np

import pandas as pd

from copper_ai import clean


def latest(raw: Path) -> Path:
    """Newest finished download. Only download_all writes COMPLETE, after every source succeeds."""
    selected = os.environ.get("COPPER_AI_SNAPSHOT")
    if selected == "original":
        return raw
    if selected:
        if date.fromisoformat(selected).isoformat() != selected:
            raise ValueError("Expected snapshot date YYYY-MM-DD")
        folder = raw / selected
        if not (folder / "COMPLETE").is_file():
            raise FileNotFoundError(f"Missing or incomplete snapshot: {folder}")
        return folder
    markers = sorted(raw.glob("????-??-??/COMPLETE"))
    return markers[-1].parent if markers else raw


def read_csv(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path, na_values=".")
    source, code, _ = path.stem.split("_", 2)
    if source == "fred":
        day, fields = "observation_date", [code]
    elif source == "yahoo":
        day, fields = "Date", ["Close", "Adj Close", "Volume", "Stock Splits", "Dividends"]
    elif source == "sina":
        day, fields = "date", ["close"]
    else:
        raise ValueError(f"Unknown source: {path.name}")
    missing = {day, *fields}.difference(frame.columns)
    if missing:
        raise ValueError(f"{path.name}: missing columns {sorted(missing)}")
    if source == "fred" and list(frame.columns) != [day, code]:
        raise ValueError(f"{path.name}: unexpected FRED columns")
    frame["date"] = pd.to_datetime(frame[day].astype(str).str[:10], format="%Y-%m-%d")
    if not frame.date.is_monotonic_increasing or not frame.date.is_unique:
        raise ValueError(f"{path.name}: unordered or duplicate dates")
    for field in fields:
        values = pd.to_numeric(frame[field], errors="raise")
        if source == "fred":
            values = values.dropna()  # scheduled closures and D-012 gaps
        if source == "yahoo" and field in {"Close", "Adj Close"} and not values.empty and pd.isna(values.iloc[-1]):
            # The last quote can be incomplete. The batch check requires every matched US session.
            values = values.iloc[:-1]
        if values.empty or not np.isfinite(values).all():
            raise ValueError(f"{path.name}: invalid {field}")
        if field in {"Volume", "Stock Splits"} and (values < 0).any():
            raise ValueError(f"{path.name}: negative {field}")
        if field in {"close", "Close", "Adj Close", "NASDAQSOX", "SP500", "DTWEXBGS"} and (values <= 0).any():
            raise ValueError(f"{path.name}: nonpositive {field}")
    return frame


def describe(path: Path) -> str:
    """Manifest cells: rows | first date | last date | duplicates | note. Raises if unreadable."""
    note = ""
    if path.suffix == ".zip":
        frame = clean.read_year(path)
    elif path.suffix == ".json":
        frame = clean._read_daily(path)
    else:
        frame = read_csv(path)
        if "Stock Splits" in frame:
            splits = frame.loc[frame["Stock Splits"] != 0, "Stock Splits"].tolist()
            note = f"Dividend-adjusted close. Splits {splits}"
    keys = ["date"]
    if "contract" in frame:
        keys.append("contract")
        note = "CU, ZN, AL, AU only"
    if frame.empty or frame["date"].isna().any():
        raise ValueError(f"{path.name}: no rows or missing dates")
    dates = frame["date"].dt.date
    return f"{len(frame)} | {dates.min()} | {dates.max()} | {frame.duplicated(keys).sum()} | {note}"


def is_logged(raw: Path, path: Path) -> bool:
    log = raw / "MANIFEST.md"
    return log.exists() and f"| `{path.relative_to(raw)}` |" in log.read_text(encoding="utf-8")


def record(raw: Path, path: Path, url: str, cells: str | None = None) -> None:
    """Add one file to the manifest."""
    cells = cells or describe(path)
    with (raw / "MANIFEST.md").open("a", encoding="utf-8") as log:
        log.write(f"| `{path.relative_to(raw)}` | {url} | {path.parent.name} | download_all | {cells} |\n")
