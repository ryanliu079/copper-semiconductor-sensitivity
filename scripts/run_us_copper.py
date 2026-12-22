"""Run the US-traded copper test (docs/EXPLORATORY_PLAN.md, E3). Needs data/raw/ only.

Usage: python scripts/run_us_copper.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd  # noqa: E402

from copper_ai import us_copper as uc  # noqa: E402
from copper_ai.model import MEANINGFUL, main_regression, summarise  # noqa: E402
from copper_ai.panel import load_us_levels  # noqa: E402
from copper_ai.paths import TABLES  # noqa: E402


def main() -> None:
    checks = uc.data_checks(uc.load_cper(), load_us_levels()["spx"].dropna().index)
    pd.Series(checks, name="value").to_csv(TABLES / "exploratory_cper_data_checks.csv", index_label="check")
    print(pd.Series(checks).to_string())
    if checks["session_mismatches"] or checks["duplicates"] or checks["missing_closes"]:
        raise SystemExit("CPER data checks failed; nothing estimated")
    if checks["zero_volume_share"] > uc.MAX_ZERO_VOLUME:
        print("UNRELIABLE: more than 2% of sessions have zero volume")

    panel, excluded = uc.build_us_panel()
    excluded[["start", "n_us_days"]].to_csv(TABLES / "exploratory_cper_excluded.csv")
    print(f"\n{len(panel)} intervals, {len(excluded)} excluded, {(panel['n_us_days'] > 1).sum()} merged")

    summarise(main_regression(panel, base=None)).to_csv(TABLES / "exploratory_cper_coefficients.csv")
    tests = uc.cper_tests(panel)
    tests.to_csv(TABLES / "exploratory_cper.csv")
    print(tests.to_string())

    key = tests.loc["key"]
    side = "above" if key["lower"] > MEANINGFUL else "below" if key["upper"] < MEANINGFUL else "includes"
    print(f"\nReading: {uc.reading(key['lower'], key['upper'])}; interval vs {MEANINGFUL}: {side}")


if __name__ == "__main__":
    main()
