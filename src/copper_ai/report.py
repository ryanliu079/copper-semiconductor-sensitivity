"""Turn the result tables into LaTeX values and build the dated two-page report."""
import subprocess
import tempfile
from pathlib import Path

import pandas as pd

from copper_ai.model import KEY_TERM
from copper_ai.paths import ROOT, TABLES

SAMPLE_END = "2026-12-21"  # the report's wording was written for this sample
EVENTS = {"Reopen": "2025-02-05", "Meta": "2025-07-31", "Week": "2026-11-16", "Monday": "2026-11-23",
          "Wednesday": "2026-11-25"}


def values(tables: Path = TABLES) -> dict[str, str]:
    """Every data-derived number in report.tex, formatted, keyed by macro name."""
    def read(name):
        return pd.read_csv(tables / f"{name}.csv", index_col=0)

    main, zinc = read("main_regression"), read("exploratory_zinc_alone")
    checks, baskets, cper = read("robustness"), read("exploratory_baskets"), read("exploratory_cper")
    stats, sizes = read("report_stats")["value"], read("effect_size")
    cases = read("case_study_returns").dropna(subset="shfe_first").set_index("shfe_first")
    out = {}

    def interval(name, row, estimate="estimate"):
        out[name] = f"{row[estimate]:+.3f}"
        out[name + "Lo"], out[name + "Hi"] = f"{row['lower']:+.3f}", f"{row['upper']:+.3f}"

    interval("Main", main.loc[KEY_TERM], "coef")
    out["Fall"] = f"{-main.at[KEY_TERM, 'coef']:.3f}"
    out["Before"] = f"{main.at['semi_ret', 'coef']:.3f}"
    interval("After", stats[[f"post_sensitivity_cu_minus_zn_{k}" for k in ("estimate", "lower", "upper")]]
             .astype(float).set_axis(["estimate", "lower", "upper"]))
    interval("Equity", main.loc["spx_ret_x_post"], "coef")
    interval("Zinc", zinc.loc[KEY_TERM], "coef")
    interval("Copper", checks.loc["copper_alone"])
    interval("Basket", baskets.loc["cu - basket4 (no zn)"])
    interval("Cper", cper.loc["key"])
    for name, row in {"Aluminium": "aluminium_base", "Fund": "smh_factor", "Trim": "drop_largest_1pct",
                      "Later": "break_2025-01-01"}.items():
        out[name] = f"{checks.at[row, 'estimate']:+.3f}"
    placebos = {f"{checks.at[row, 'estimate']:.3f}" for row in checks.index if row.startswith("placebo_")}
    if len(placebos) != 1:
        raise ValueError(f"the report quotes one figure for both placebos, found {sorted(placebos)}")
    out["Placebo"] = placebos.pop()

    out["Count"] = f"{int(stats['n_obs']):,}"
    for name, day in {"Start": checks.at["copper_alone", "start"], "End": checks.at["copper_alone", "end"]}.items():
        day = pd.Timestamp(day)
        out[name] = f"{day.day} {day:%B %Y}"
    out["Peak"] = f"{float(stats['rolling_peak']):.2f}"
    out["PeakMonth"] = f"{pd.Timestamp(stats['rolling_peak_date']):%B %Y}"
    out["CorrPre"], out["CorrPost"] = (f"{float(stats[f'corr_semi_spx_{k}']):.2f}" for k in ("pre", "post"))
    for name, row in {"FitWithout": "r2_without_semi", "FitFull": "r2_full", "FitGain": "r2_increment_semi"}.items():
        out[name] = f"{100 * float(stats[row]):.2f}"

    out["Tonnes"] = f"{sizes.at['Baseline', 'extra_copper_t']:,.0f}"
    for name, row in {"Size": "Baseline", "SizeLow": "Joint low effect", "SizeHigh": "Joint high effect"}.items():
        out[name] = f"{sizes.at[row, 'price_effect_pct']:.2f}"
    for name, first in EVENTS.items():
        for part, column in {"Cu": "cu_log_pct", "Zn": "zn_log_pct", "Semi": "semi_log_pct"}.items():
            out[name + part] = f"{cases.at[first, column]:+.2f}"
    return out


def write_values(tables: Path = TABLES) -> None:
    (tables / "report_values.tex").write_text(
        "".join(rf"\newcommand{{\study{k}}}{{{v}}}" + "\n" for k, v in values(tables).items()))


def build_pdf(outcome: dict, tables: Path = TABLES) -> None:
    """Compile the report. Refuses if the result no longer matches its written conclusions."""
    end = pd.read_csv(tables / "robustness.csv", index_col=0).at["copper_alone", "end"]
    if end != SAMPLE_END or outcome["verdict"] != "challenges":
        raise ValueError("Review the report's wording before publishing another sample or verdict")
    write_values(tables)
    with tempfile.TemporaryDirectory() as tmp:
        for _ in range(2):  # the second pass settles references
            subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", f"-output-directory={tmp}",
                            "report.tex"], cwd=ROOT / "reports", check=True, stdout=subprocess.DEVNULL)
        log = (Path(tmp) / "report.log").read_text(errors="replace")
        if "Overfull" in log or "(2 pages," not in log:
            raise ValueError("Check report layout and page count")
        (ROOT / "reports/report.pdf").write_bytes((Path(tmp) / "report.pdf").read_bytes())
