"""Rebuild exploratory London comparison from raw archives."""

import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
os.environ["COPPER_AI_SNAPSHOT"] = "original"

from copper_ai.london import build, compare
from copper_ai.paths import DATA_PROCESSED, TABLES

if __name__ == "__main__":
    panel = build()
    panel.to_csv(DATA_PROCESSED / "london.csv")
    results = compare(panel)
    results.to_csv(TABLES / "london_timing.csv", index=False)
    print(
        results[
            [
                "window",
                "metal",
                "n",
                "pre_days",
                "pre",
                "post",
                "change",
                "change_lo",
                "change_hi",
                "change_p",
            ]
        ]
        .round(4)
        .to_string(index=False)
    )
