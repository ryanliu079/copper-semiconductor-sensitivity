"""Charts for the report. Each is saved as PNG and SVG, by default in outputs/figures/.

Figures are drawn at their printed size (about half a page wide), so font sizes are the
sizes on paper. They are built on matplotlib's Figure with an explicit Agg canvas rather
than pyplot: no global backend is changed and no figure stays registered after saving.
"""
from pathlib import Path

import matplotlib as mpl
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.dates import DateFormatter, YearLocator
from matplotlib.figure import Figure

from copper_ai.paths import FIGURES, POST_DATE

SAMPLE_START = "2018-01-01"
CORRELATION_WINDOWS = (60, 252)

FIGSIZE_IN = (3.6, 2.8)
PNG_DPI = 200

BLUE = "#257de0"
ORANGE = "#f47230"
INK = "#191919"
INK_MUTED = "#666666"
GRID = "#e4e4e4"

STYLE = {
    "font.size": 8,
    "axes.labelsize": 8,
    "xtick.labelsize": 7.5,
    "ytick.labelsize": 7.5,
    "legend.fontsize": 7.5,
    "text.color": INK,
    "axes.labelcolor": INK,
    "axes.edgecolor": INK_MUTED,
    "axes.linewidth": 0.6,
    "xtick.color": INK_MUTED,
    "ytick.color": INK_MUTED,
    "axes.unicode_minus": True,
    "svg.hashsalt": "copper_ai",  # stable SVG ids, so reruns give identical files
}


def rolling_correlation(cu_ret: pd.Series, au_ret: pd.Series, window: int) -> pd.Series:
    """Rolling correlation over the last `window` sessions on which both returns exist.

    Dates before the first full window are dropped, not filled from a shorter one.
    """
    pair = pd.concat({"cu_ret": cu_ret, "au_ret": au_ret}, axis=1).sort_index().dropna()
    corr = pair["cu_ret"].rolling(window, min_periods=window).corr(pair["au_ret"])
    return corr.iloc[window - 1 :].rename(f"corr_{window}")


def _new_axes() -> tuple[Figure, Axes]:
    fig = Figure(figsize=FIGSIZE_IN, facecolor="white", layout="constrained")
    FigureCanvasAgg(fig)
    ax = fig.add_subplot()
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color=GRID, linewidth=0.5)
    ax.set_axisbelow(True)
    return fig, ax


def _finish(fig: Figure, ax: Axes, out_dir: Path | str, name: str) -> Path:
    """Add the zero and ChatGPT lines and the date axis, then save. Returns the PNG path."""
    ax.axhline(0, color=INK_MUTED, linewidth=0.8, zorder=1.5)
    launch = pd.Timestamp(POST_DATE)
    ax.axvline(launch, color=INK_MUTED, linewidth=0.9, linestyle=(0, (5, 3)), zorder=1.5)
    # Above the plot area, so it cannot cover the data.
    ax.annotate(
        "ChatGPT launch",
        xy=(launch, 1),
        xycoords=("data", "axes fraction"),
        xytext=(0, 2),
        textcoords="offset points",
        ha="center",
        va="bottom",
        fontsize=7.5,
    )
    ax.xaxis.set_major_locator(YearLocator(2))
    ax.xaxis.set_major_formatter(DateFormatter("%Y"))
    ax.margins(x=0.02)

    return _save(fig, out_dir, name)


def _save(fig: Figure, out_dir: Path | str, name: str) -> Path:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    png = out_dir / f"{name}.png"
    fig.savefig(png, dpi=PNG_DPI)
    fig.savefig(out_dir / f"{name}.svg", metadata={"Date": None})
    fig.savefig(out_dir / f"{name}.pdf", metadata={"CreationDate": None})  # vector copy for LaTeX
    fig.clear()
    return png


def _legend(ax: Axes, ncols: int) -> None:
    """Legend in its own row, above the ChatGPT label."""
    ax.legend(
        loc="lower left",
        bbox_to_anchor=(0, 1.07),
        ncols=ncols,
        frameon=False,
        borderaxespad=0,
        handlelength=1.6,
        columnspacing=1.5,
    )


def plot_rolling_sensitivity(
    df: pd.DataFrame, out_dir: Path | str = FIGURES, name: str = "rolling_sensitivity"
) -> Path:
    """Rolling copper-minus-zinc coefficient on the semiconductor return, with its 95% band.

    `df` is indexed by window end date with columns coef, lower, upper. Both returns must
    be in the same units, so the coefficient is percentage points per 1% semiconductor move.
    """
    missing = {"coef", "lower", "upper"} - set(df.columns)
    if missing:
        raise ValueError(f"missing columns: {sorted(missing)}")
    df = df.sort_index()
    if df["coef"].notna().sum() == 0:
        raise ValueError("no coefficients to plot")
    if ((df["lower"] > df["coef"]) | (df["coef"] > df["upper"])).any():
        raise ValueError("coef must lie between lower and upper")

    with mpl.rc_context(STYLE):
        fig, ax = _new_axes()
        ax.fill_between(
            df.index, df["lower"], df["upper"],
            color=BLUE, alpha=0.2, linewidth=0, label="95% confidence band",
        )
        ax.plot(df.index, df["coef"], color=BLUE, linewidth=1.4, label="Coefficient")
        ax.set_xlabel("Window end date (year)")
        ax.set_ylabel("Copper − zinc return (pct. points)\nper 1% semiconductor return")
        _legend(ax, ncols=2)
        return _finish(fig, ax, out_dir, name)


def plot_copper_gold_correlation(
    cu_ret: pd.Series,
    au_ret: pd.Series,
    out_dir: Path | str = FIGURES,
    name: str = "copper_gold_correlation",
) -> Path:
    """60- and 252-session rolling copper-gold correlations. Background only, not an AI test.

    Uses returns from January 2018, so each line starts one full window after that.
    """
    colours = dict(zip(CORRELATION_WINDOWS, (ORANGE, BLUE)))
    widths = dict(zip(CORRELATION_WINDOWS, (0.9, 1.8)))  # also separates them in greyscale

    with mpl.rc_context(STYLE):
        fig, ax = _new_axes()
        for window in CORRELATION_WINDOWS:
            corr = rolling_correlation(
                cu_ret.sort_index().loc[SAMPLE_START:],
                au_ret.sort_index().loc[SAMPLE_START:],
                window,
            )
            if corr.empty:
                raise ValueError(f"fewer than {window} common sessions from {SAMPLE_START}")
            ax.plot(
                corr.index, corr, color=colours[window], linewidth=widths[window],
                label=f"{window} sessions",
            )
        ax.set_xlabel("Window end date (year)")
        ax.set_ylabel("Correlation of daily returns\n(−1 to 1, no units)")
        _legend(ax, ncols=2)
        return _finish(fig, ax, out_dir, name)


GAMMA_LABELS = {
    "main": "Main: copper − zinc",
    "smh_factor": "SMH as chip factor",
    "drop_largest_1pct": "Largest 1% of days dropped",
    "break_2025-01-01": "Break at Jan 2025",
    "aluminium_base": "Copper − aluminium",
    "copper_alone": "Copper alone",
    "zinc_alone": "Zinc alone (exploratory)",
    "placebo_2020-01-01": "Placebo: Jan 2020",
    "placebo_2021-01-01": "Placebo: Jan 2021",
}


def plot_gamma_comparison(
    df: pd.DataFrame, threshold: float, out_dir: Path | str = FIGURES, name: str = "gamma_comparison"
) -> Path:
    """Estimated change in semiconductor sensitivity, with 95% intervals, one row per test.

    `df` is indexed by the keys of GAMMA_LABELS with columns estimate, lower, upper.
    """
    df = df.loc[list(GAMMA_LABELS)]
    with mpl.rc_context(STYLE):
        fig, ax = _new_axes()
        fig.set_size_inches(6.6, 2.7)
        ax.grid(axis="y", visible=False)
        ax.grid(axis="x", color=GRID, linewidth=0.5)
        for y, (key, row) in enumerate(df.iterrows()):
            colour = BLUE if key == "main" else INK_MUTED
            ax.plot([row["lower"], row["upper"]], [y, y], color=colour, linewidth=2.2 if key == "main" else 1.2)
            ax.plot(row["estimate"], y, "o", color=colour, markersize=6 if key == "main" else 4.5,
                    markerfacecolor="white" if key == "zinc_alone" else colour)
        ax.set_yticks(range(len(df)), [GAMMA_LABELS[k] for k in df.index])
        ax.tick_params(axis="y", length=0, labelcolor=INK)
        ax.invert_yaxis()
        ax.axvline(0, color=INK_MUTED, linewidth=0.8, zorder=1.5)
        ax.axvline(threshold, color=ORANGE, linewidth=1, linestyle=(0, (5, 3)), zorder=1.5)
        ax.annotate(f"Meaningful rise: {threshold:g}", xy=(threshold, 1), xycoords=("data", "axes fraction"),
                    xytext=(0, 2), textcoords="offset points", ha="center", va="bottom", fontsize=7.5)
        ax.set_xlabel("Change in sensitivity after the break (pct. points per 1% semiconductor return)")
        return _save(fig, out_dir, name)
