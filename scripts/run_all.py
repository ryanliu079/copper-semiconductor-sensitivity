"""Rerun the analysis from data/raw/.

Usage: python scripts/run_all.py [--download] [--report]
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from copper_ai import download, effect_size, model, panel, plots, report  # noqa: E402
from copper_ai.paths import DATA_PROCESSED, TABLES  # noqa: E402

import pandas as pd  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--download", action="store_true", help="fetch new raw files first")
    parser.add_argument("--report", action="store_true", help="compile the dated two-page report with pdflatex")
    args = parser.parse_args()

    if args.download:
        download.download_all()
    data = panel.build_panel()
    print(f"panel: {len(data)} observations, {data.index[0].date()} to {data.index[-1].date()}")

    daily = pd.read_csv(DATA_PROCESSED / "shfe_daily_returns.csv", index_col="date", parse_dates=True)
    plots.plot_copper_gold_correlation(daily["cu_ret"], daily["au_ret"])
    effect_size.write_effect_size_table()

    result = model.main_regression(data)
    main_table = model.summarise(result)
    main_table.to_csv(TABLES / "main_regression.csv")
    checks = model.robustness(data)
    checks.to_csv(TABLES / "robustness.csv")
    rolling = model.rolling_sensitivity(data)
    plots.plot_rolling_sensitivity(rolling)

    # Exploratory, not pre-specified: the same regression with zinc alone on the left.
    zinc_result = model.main_regression(data.assign(cu_ret=data["zn_ret"]), base=None)
    zinc = model.summarise(zinc_result)
    zinc.to_csv(TABLES / "exploratory_zinc_alone.csv")
    gammas = pd.concat([
        main_table.loc[[model.KEY_TERM]].rename(index={model.KEY_TERM: "main"}, columns={"coef": "estimate"}),
        checks,
        zinc.loc[[model.KEY_TERM]].rename(index={model.KEY_TERM: "zinc_alone"}, columns={"coef": "estimate"}),
    ])
    plots.plot_gamma_comparison(gammas, threshold=model.MEANINGFUL)

    key = main_table.loc[model.KEY_TERM]
    placebos = checks.loc[[f"placebo_{d}" for d in model.PLACEBO_DATES], "estimate"]
    outcome = model.verdict(key["coef"], key["lower"], key["upper"], placebos)
    (TABLES / "verdict.json").write_text(json.dumps(outcome, indent=2) + "\n")
    excluded = pd.read_csv(DATA_PROCESSED / "excluded_intervals.csv")
    report.write_statistics(data, result, zinc_result, rolling, checks, excluded)
    if args.report:
        report.build_pdf(data, outcome)
    print(main_table.to_string(), checks.to_string(), outcome, sep="\n\n")


if __name__ == "__main__":
    main()
