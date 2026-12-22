"""Run the exploratory tests in docs/EXPLORATORY_PLAN.md. Needs data/raw/ only.

Usage: python scripts/run_exploratory.py
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd  # noqa: E402

from copper_ai import exploratory as ex  # noqa: E402
from copper_ai.futures import shfe_returns  # noqa: E402
from copper_ai.panel import build_panel, load_contracts  # noqa: E402
from copper_ai.paths import TABLES  # noqa: E402

SERIES = ("cu - zn", "cu - basket5", "cu alone", "zn alone")


def _search(job):
    label, panel, y = job
    keep = y.notna()
    return label, *ex.break_search(panel[keep], y[keep])


def main() -> None:
    daily = shfe_returns(load_contracts(ex.EXTRA, "shfe_contracts_extra"), ex.EXTRA)
    panel = ex.add_metals(build_panel(), daily)

    baskets = ex.basket_tests(panel)
    baskets.to_csv(TABLES / "exploratory_baskets.csv")
    print(baskets.to_string())

    ys = ex.dependents(panel) | {"cu - zn": panel["cu_ret"] - panel["zn_ret"]}
    jobs = [(label, panel, ys[label]) for label in SERIES]
    with ProcessPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(_search, jobs))
    summary = pd.DataFrame({label: s for label, s, _ in results}).T
    summary.to_csv(TABLES / "exploratory_breaks.csv", index_label="series")
    pd.concat({label: path for label, _, path in results}, names=["series"]).to_csv(TABLES / "exploratory_break_paths.csv")
    print(summary.to_string())


if __name__ == "__main__":
    main()
