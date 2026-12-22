"""Log downloaded raw files in data/raw/MANIFEST.md (AGENTS.md section 3)."""
from pathlib import Path

import pandas as pd

from copper_ai import clean


def _describe(path: Path, shfe: pd.DataFrame | None) -> tuple:
    """(rows, first date, last date, duplicate count, note) for one raw file."""
    if path.name.startswith("shfe_"):
        rows = shfe[shfe["source"] == path.name]
        if rows.empty:  # daily file already covered by a yearly zip
            return "", "", "", "", "Not used: covered by the yearly file"
        dates = rows["date"].dt.date
        return len(rows), dates.min(), dates.max(), int(rows.duplicated(["contract", "date"]).sum()), \
            "Rows count CU, ZN, AL, AU contracts only"
    df = pd.read_csv(path, na_values=".")
    dates = df.iloc[:, 0].astype(str).str[:10]
    note = f"{int(df.iloc[:, 1].isna().sum())} blank" if path.name.startswith("fred_") else ""
    return len(df), dates.iloc[0], dates.iloc[-1], int(dates.duplicated().sum()), note


def log_manifest(records: list[tuple[Path, str]], agent: str = "pipeline") -> None:
    if not records:
        return
    raw = records[0][0].parent
    shfe = clean.load_shfe(raw) if any(p.name.startswith("shfe_") for p, _ in records) else None
    lines = []
    for path, url in records:
        rows, first, last, duplicates, note = _describe(path, shfe)
        downloaded = path.stem.rsplit("_", 1)[1]
        lines.append(f"| `{path.name}` | {url} | {downloaded} | {agent} | {rows} | {first} | {last} | {duplicates} | {note} |")
    with open(raw / "MANIFEST.md", "a") as f:
        f.write("\n".join(lines) + "\n")
