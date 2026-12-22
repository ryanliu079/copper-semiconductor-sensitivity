"""Reproducible statistics for the dated two-page report."""
from pathlib import Path
import subprocess
import tempfile

import pandas as pd
import statsmodels.api as sm

from copper_ai import model, effect_size
from copper_ai.paths import ROOT, TABLES

# SHFE close dates. US sessions in the panel are already aligned and compounded.
EVENTS = {
    "Asia": ["2025-01-27"], "Reopen": ["2025-02-05"], "Alphabet": ["2025-02-06"],
    "Meta": ["2025-07-31"], "Next": ["2025-08-01"],
    "Week": [f"2026-11-{d}" for d in range(16, 21)],
    "Monday": ["2026-11-23"], "Tuesday": ["2026-11-24"], "Wednesday": ["2026-11-25"],
}


def event_returns(panel):
    rows = {}
    for name, dates in EVENTS.items():
        window = panel.loc[pd.to_datetime(dates)]
        # Do not quietly include a previous SHFE session after a holiday merge.
        if not window.n_shfe_days.eq(1).all():
            raise ValueError(f"unexpected SHFE aggregation in {name}")
        moves = window[["cu_ret", "zn_ret", "semi_ret"]].sum(skipna=False) * 100
        if moves.isna().any():
            raise ValueError(f"incomplete event window {name}")
        rows[name] = dict(start=dates[0], end=dates[-1], us_end=window.us_session.iloc[-1], **moves)
    return pd.DataFrame.from_dict(rows, orient="index").rename_axis("window")


def slopes(result):
    row = {}
    for name, term in [("pre", "semi_ret"), ("post", "semi_ret + semi_x_post"), ("change", model.KEY_TERM)]:
        contrast = result.t_test(term + " = 0")
        row[name] = contrast.effect.item()
        row[name + "_lo"], row[name + "_hi"] = contrast.conf_int()[0]
    return row


def write_statistics(panel, result, zinc, rolling, checks, excluded, out=TABLES):
    copper = model.main_regression(panel, base=None)
    estimates = pd.DataFrame.from_dict({
        "Spread": slopes(result), "Copper": slopes(copper), "Zinc": slopes(zinc)
    }, orient="index")
    estimates.to_csv(out / "sensitivity.csv", index_label="series")
    design = pd.DataFrame(result.model.exog, columns=result.model.exog_names)
    reduced = sm.OLS(result.model.endog, design.drop(columns=["semi_ret", model.KEY_TERM])).fit()
    peak = rolling.coef.idxmax()
    stats = dict(FullFit=result.rsquared * 100, ReducedFit=reduced.rsquared * 100,
                 Gain=(result.rsquared - reduced.rsquared) * 100, Peak=rolling.loc[peak, "coef"],
                 PeakDate=peak.strftime("%d %B %Y"), Count=f"{len(panel):,}",
                 Start=panel.index.min().strftime("%d %B %Y").lstrip("0"),
                 End=panel.index.max().strftime("%d %B %Y").lstrip("0"),
                 Lags=result.cov_kwds["maxlags"], Excluded=len(excluded))
    for flag, name in enumerate(["Before", "After"]):
        sub = panel.loc[panel.post == flag]
        stats[name] = sub.spx_ret.corr(sub.semi_ret)
    pd.Series(stats).to_csv(out / "descriptives.csv", header=["value"], index_label="statistic")
    # Earlier samples can still run the model without generating the dated publication.
    if panel.index.max() < pd.Timestamp("2026-11-25"):
        return
    events = event_returns(panel)
    events.to_csv(out / "event_log_pct.csv")
    values = {k: f"{v:.2f}" if isinstance(v, float) else str(v) for k, v in stats.items()}
    for key in ("ReducedFit", "FullFit", "Gain"):
        values[key] = f"{stats[key]:.3f}"
    for name, row in estimates.iterrows():
        for key, value in row.items():
            values[name + key.replace("_", "")] = f"{value:+.3f}"
    for name, row in events.iterrows():
        for metal in ("cu", "zn", "semi"):
            values[name + metal] = f"{row[metal + '_ret']:+.2f}"
    for label, key in {"Fund": "smh_factor", "Trim": "drop_largest_1pct", "Later": "break_2025-01-01",
                       "Aluminium": "aluminium_base"}.items():
        values[label] = f"{checks.at[key, 'estimate']:+.3f}"
    sizes = effect_size.sensitivity_table().set_index("case")
    values["Tonnes"] = f"{sizes.at['Baseline', 'extra_copper_t']:,.0f}"
    for label, key in [("Base", "Baseline"), ("Low", "Joint low effect"), ("High", "Joint high effect")]:
        values[label] = f"{sizes.at[key, 'price_effect_pct']:.2f}"
    (out / "report_values.tex").write_text("".join(
        rf"\newcommand{{\study{k}}}{{{v}}}" + "\n" for k, v in values.items()))


def build_pdf(panel, verdict):
    """Keep dated editorial conclusions separate from future data refreshes."""
    if str(panel.index.max().date()) != "2026-12-21" or verdict["verdict"] != "challenges":
        raise ValueError("Review the dated report narrative before publishing another sample")
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error",
                        f"-output-directory={tmp}", "report.tex"], cwd=ROOT / "reports", check=True)
        log = (Path(tmp) / "report.log").read_text(errors="replace")
        if "Overfull" in log or "(2 pages," not in log:
            raise ValueError("Check report layout and page count")
        (ROOT / "reports/report.pdf").write_bytes((Path(tmp) / "report.pdf").read_bytes())
