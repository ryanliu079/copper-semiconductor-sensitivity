"""Reproduce the 24 Dec 2026 intraday study from the archived inputs."""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
os.environ["COPPER_AI_SNAPSHOT"] = "original"

from copper_ai.paths import TABLES, DATA_PROCESSED
from copper_ai.transmission_data import build, clock_panel
from copper_ai.transmission import run, clock_models
from copper_ai.transmission_plot import plot


def main():
    panels, sessions, checks = build()
    if not sessions.official.eq(sessions.archive).all():
        raise ValueError("Shanghai daily close reconciliation failed")
    for k, p in panels.items():
        p.to_csv(DATA_PROCESSED / f"timing_{k}.csv")
    sessions.to_csv(TABLES / "timing_sessions.csv")
    checks.to_csv(TABLES / "timing_etf_checks.csv", index=False)
    results = run(panels, sessions)
    results.to_csv(TABLES / "timing_results.csv", index=False)
    plot(results)
    clock = clock_panel(sessions)
    clock.to_csv(DATA_PROCESSED / "timing_clock.csv")
    exploratory = clock_models(clock)
    exploratory.to_csv(TABLES / "timing_clock.csv", index=False)
    print(exploratory.round(5).to_string(index=False))
    print(
        results.query("check=='main'")[
            [
                "source",
                "window",
                "pre",
                "pre_p",
                "post",
                "post_p",
                "change",
                "change_lo",
                "change_hi",
                "change_p",
                "holm",
            ]
        ]
        .round(5)
        .to_string(index=False)
    )


if __name__ == "__main__":
    main()
