"""Keep the original flat raw archive and each later download in its own dated folder."""
from pathlib import Path

import pandas as pd

from copper_ai import clean


def latest(raw: Path) -> Path:
    """Newest finished download. Only download_all writes COMPLETE, after every source succeeds."""
    markers = sorted(raw.glob("????-??-??/COMPLETE"))
    return markers[-1].parent if markers else raw


def describe(path: Path) -> str:
    """Manifest cells: rows | first date | last date | duplicates | note. Raises if unreadable."""
    note = ""
    if path.suffix == ".zip":
        frame = clean.read_year(path)
    elif path.suffix == ".json":
        frame = clean._read_daily(path)
    else:
        frame = pd.read_csv(path, na_values=".")
        frame["date"] = pd.to_datetime(frame.iloc[:, 0].astype(str).str[:10])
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
