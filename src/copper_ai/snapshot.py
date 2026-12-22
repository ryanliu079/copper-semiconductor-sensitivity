"""Keep the original flat raw archive and each subsequent download separate."""
from pathlib import Path

import pandas as pd

from copper_ai import clean


def latest(raw: Path) -> Path:
    # Only download_all writes COMPLETE, after all sources and manifest rows succeed.
    markers = sorted(raw.glob("????-??-??/COMPLETE"))
    return markers[-1].parent if markers else raw


def record(raw: Path, path: Path, url: str) -> None:
    """Log each file immediately, including files from an interrupted refresh."""
    note = ""
    try:
        if path.suffix == ".zip":
            frame = clean.read_year(path)
        elif path.suffix == ".json":
            frame = clean._read_daily(path)
        else:
            frame = pd.read_csv(path, na_values=".")
            frame["date"] = pd.to_datetime(frame.iloc[:, 0].astype(str).str[:10])
            if "Stock Splits" in frame:
                note = "Dividend-adjusted close. Splits " + str(
                    frame.loc[frame["Stock Splits"] != 0, "Stock Splits"].tolist())
        keys = ["date"]
        if "contract" in frame:
            keys.append("contract")
            note = "CU, ZN, AL, AU only"
        if frame.empty or frame.date.isna().any():
            raise ValueError(f"missing dates in {path}")
        stats = f"{len(frame)} | {frame.date.min().date()} | {frame.date.max().date()} | {frame.duplicated(keys).sum()}"
    except Exception:
        stats, note = "TODO | TODO | TODO | TODO", "Invalid file, refresh incomplete"
        raise
    finally:
        with (raw / "MANIFEST.md").open("a", encoding="utf-8") as log:
            log.write(f"| `{path.relative_to(raw)}` | {url} | {path.parent.name} | download_all | {stats} | {note} |\n")
