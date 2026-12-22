"""Turn the result tables into LaTeX values and build the dated two-page report."""
import subprocess
import tempfile
from pathlib import Path

import pandas as pd

from copper_ai.model import KEY_TERM, MEANINGFUL
from copper_ai.us_copper import MAX_ZERO_VOLUME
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


def check_narrative(tables: Path) -> None:
    """Check the unrounded results behind directional claims in the dated text."""
    def read(name):
        return pd.read_csv(tables / f"{name}.csv", index_col=0)

    main = read("main_regression")
    gamma = main.loc[KEY_TERM]
    checks = read("robustness")
    stats = read("report_stats")["value"]
    cper = read("exploratory_cper").loc["key"]
    baskets = read("exploratory_baskets")
    breaks = read("exploratory_breaks").loc["cu - zn"]
    post = "post_sensitivity_cu_minus_zn_"
    copper = checks.loc["copper_alone"]
    claims = {
        "dated sample": gamma.start == "2018-01-02" and gamma.end == SAMPLE_END
                         and gamma.n == int(stats.n_obs) == 2069,
        "relative decline": gamma.lower <= gamma.coef <= gamma.upper < 0,
        "positive pre-period slope": main.at["semi_ret", "coef"] > 0,
        "post-period interval": float(stats[post + "lower"]) <= 0 <= float(stats[post + "upper"]),
        "equity coefficient": main.at["spx_ret_x_post", "coef"] > 0,
        "copper alone": copper.lower <= 0 and copper.upper >= MEANINGFUL,
        "zinc alone": read("exploratory_zinc_alone").at[KEY_TERM, "lower"] > 0,
        "aluminium": checks.at["aluminium_base", "lower"] <= 0 <= checks.at["aluminium_base", "upper"],
        "basket": baskets.at["cu - basket4 (no zn)", "lower"] <= 0 <= baskets.at["cu - basket4 (no zn)", "upper"]
                  and baskets.at["zn - basket4 (no zn)", "lower"] > 0,
        "CPER": cper.lower <= 0 and cper.upper >= MEANINGFUL,
        "CPER liquidity": float(read("exploratory_cper_data_checks").at["zero_volume_share", "value"])
                          <= MAX_ZERO_VOLUME,
        "break timing": breaks.p_value < 0.05 and breaks.obs_from_launch > 63,
        "rolling peak": pd.Timestamp(stats.rolling_peak_date) < pd.Timestamp("2022-11-30"),
    }
    for name, row in checks.iterrows():
        if name.startswith("placebo_"):
            claims[name] = row.lower <= 0 < row.estimate <= row.upper
        elif name not in ("aluminium_base", "copper_alone"):
            claims[name] = row.estimate < 0
    failed = [key for key, supported in claims.items() if not supported]
    if failed:
        raise ValueError("Review the report's wording for " + ", ".join(failed))


def appendix_text(tables: Path = TABLES) -> str:
    """Render the three exploratory tables from the same files used for the PDF."""
    def read(name):
        return pd.read_csv(tables / f"{name}.csv", index_col=0)

    def number(value):
        return f"{value:+.3f}".replace("-", "−")

    def interval(label, row, count=False):
        bounds = f"{number(row.lower)} to {number(row.upper)}"
        suffix = f" {int(row.n):,} |" if count else ""
        return f"| {label} | {number(row.estimate)} | {bounds} |{suffix}"

    baskets = read("exploratory_baskets")
    main = read("main_regression").loc[KEY_TERM].rename({"coef": "estimate"})
    rows = [interval("Copper − zinc (main result)", main)]
    for key, label in [("cu - basket4 (no zn)", "Copper − four-metal basket"),
                       ("zn - basket4 (no zn)", "Zinc − four-metal basket"),
                       ("cu - basket5", "Copper − five-metal basket (with zinc)")]:
        rows.append(interval(label, baskets.loc[key]))
    breaks = read("exploratory_breaks")
    dates = []
    for key, label in [("cu - zn", "Copper − zinc"), ("cu - basket5", "Copper − five-metal basket"),
                       ("cu alone", "Copper alone"), ("zn alone", "Zinc alone")]:
        row = breaks.loc[key]
        day = pd.Timestamp(row.best_date)
        dates.append(f"| {label} | {day.day} {day:%B %Y} | {row.p_value:.3f} |")
    cper = read("exploratory_cper")
    labels = {
        "key": "CPER, full sample (key test)",
        "check_no_tariff_window": "Without 25 Feb to 1 Aug 2025 (US copper tariff news)",
        "descriptive_drop_largest_1pct": "Largest 1% of days dropped",
        "descriptive_smh_factor": "SMH as the semiconductor factor",
        "descriptive_placebo_2020-01-01": "Placebo break, January 2020",
        "descriptive_placebo_2021-01-01": "Placebo break, January 2021",
    }
    us = [interval(label, cper.loc[key], count=True) for key, label in labels.items()]
    liquidity = read("exploratory_cper_data_checks")["value"]
    template = (ROOT / "reports/exploratory_appendix.md.in").read_text()
    return template.format(n=int(main.n), early=float(liquidity["median_volume_2018"]),
                           late=float(liquidity["median_volume_2026"]), zero=int(liquidity["zero_volume_days"]),
                           baskets="\n".join(rows), breaks="\n".join(dates), cper="\n".join(us),
                           lag=int(breaks.at["cu - zn", "obs_from_launch"]),
                           share=-100 * baskets.at["zn - basket4 (no zn)", "estimate"] / main.estimate)


def write_values(tables: Path = TABLES) -> None:
    (tables / "report_values.tex").write_text(
        "".join(rf"\newcommand{{\study{k}}}{{{v}}}" + "\n" for k, v in values(tables).items()))


def build_pdf(outcome: dict, tables: Path = TABLES) -> None:
    """Compile the report. Refuses if the result no longer matches its written conclusions."""
    end = pd.read_csv(tables / "robustness.csv", index_col=0).at["copper_alone", "end"]
    if end != SAMPLE_END or outcome["verdict"] != "challenges":
        raise ValueError("Review the report's wording before publishing another sample or verdict")
    check_narrative(tables)
    appendix = appendix_text(tables)
    write_values(tables)
    with tempfile.TemporaryDirectory() as tmp:
        for _ in range(2):  # the second pass settles references
            subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", f"-output-directory={tmp}",
                            "report.tex"], cwd=ROOT / "reports", check=True, stdout=subprocess.DEVNULL)
        log = (Path(tmp) / "report.log").read_text(errors="replace")
        if "Overfull" in log or "(2 pages," not in log:
            raise ValueError("Check report layout and page count")
        (ROOT / "reports/exploratory_appendix.md").write_text(appendix)
        (ROOT / "reports/report.pdf").write_bytes((Path(tmp) / "report.pdf").read_bytes())
