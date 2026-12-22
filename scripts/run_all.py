"""Rerun the analysis from data/raw/.

Usage: python scripts/run_all.py [--download | --snapshot original|YYYY-MM-DD] [--report]

--report also runs the exploratory tests, then rebuilds reports/report.pdf (needs pdflatex).
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from copper_ai import download, effect_size, model, panel, plots, report, report_stats  # noqa: E402
from copper_ai.paths import DATA_PROCESSED, TABLES  # noqa: E402

import pandas as pd  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser()
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--snapshot", help="original flat archive or a completed YYYY-MM-DD folder")
    source.add_argument("--download", action="store_true", help="fetch new raw files first")
    parser.add_argument("--report", action="store_true", help="also run the exploratory tests and build the PDF")
    args = parser.parse_args()

    if args.snapshot:
        os.environ["COPPER_AI_SNAPSHOT"] = args.snapshot
    elif args.download:
        os.environ.pop("COPPER_AI_SNAPSHOT", None)
        download.download_all()
    data = panel.build_panel()
    print(f"panel: {len(data)} observations, {data.index[0].date()} to {data.index[-1].date()}")

    daily = pd.read_csv(DATA_PROCESSED / "shfe_daily_returns.csv", index_col="date", parse_dates=True)
    plots.plot_copper_gold_correlation(daily["cu_ret"], daily["au_ret"])
    effect_size.write_effect_size_table()

    main_fit = model.main_regression(data)
    main_table = model.summarise(main_fit)
    main_table.to_csv(TABLES / "main_regression.csv")
    checks = model.robustness(data)
    checks.to_csv(TABLES / "robustness.csv")
    rolling = model.rolling_sensitivity(data)
    plots.plot_rolling_sensitivity(rolling)

    # Exploratory, not pre-specified: the same regression with zinc alone on the left.
    zinc_fit = model.main_regression(data.assign(cu_ret=data["zn_ret"]), base=None)
    zinc = model.summarise(zinc_fit)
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

    # Descriptive numbers and event returns quoted in reports/.
    excluded = pd.read_csv(DATA_PROCESSED / "excluded_intervals.csv", index_col="date", parse_dates=True)
    copper_fit = model.main_regression(data, base=None)
    stats = report_stats.report_stats(main_fit, copper_fit, zinc_fit, data, excluded, daily, rolling)
    stats.to_csv(TABLES / "report_stats.csv")
    cases = report_stats.case_study_returns(daily, panel.load_us_levels()["semi"])
    cases.to_csv(TABLES / "case_study_returns.csv", index=False)
    if args.report:
        scripts = [Path(__file__).with_name(f"{name}.py") for name in ("run_exploratory", "run_us_copper")]
        jobs = [subprocess.Popen([sys.executable, str(s)]) for s in scripts]
        if any([job.wait() for job in jobs]):
            raise SystemExit("an exploratory script failed; the report was not rebuilt")
        report.build_pdf(outcome)
    print(main_table.to_string(), checks.to_string(), outcome, sep="\n\n")


if __name__ == "__main__":
    main()
