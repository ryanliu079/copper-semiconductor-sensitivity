"""F4 step 5 of docs/EXTENSION_SPEC.md: when did sensitivity change, without assuming ChatGPT?

Single break: the existing sup-Wald search (exploratory.break_search) on weekly semiconductor
and daily Nasdaq-100 sensitivity. Several breaks: least squares over all partitions of the
weekly copper equation, with the number of breaks chosen by BIC.
"""
from concurrent.futures import ProcessPoolExecutor

import matplotlib as mpl
import numpy as np
import pandas as pd
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.dates import DateFormatter, YearLocator
from matplotlib.figure import Figure

from copper_ai import ext_data as d
from copper_ai import exploratory as ex
from copper_ai.model import CONTROLS
from copper_ai.paths import FIGURES, POST_DATE, TABLES
from copper_ai.plots import BLUE, GRID, INK_MUTED, ORANGE, STYLE, _save

SEED = 20261224
WINDOW = {"daily": 63, "weekly": 13}  # observations either side of the launch
MAX_BREAKS = 3
MIN_SHARE = 0.15
SEARCHES = [("weekly", "semi_ret", "cu"), ("weekly", "semi_ret", "cu - basket4"),
            ("daily", "ndx_ret", "cu"), ("daily", "ndx_ret", "cu - basket4")]


def single_break(freq: str, factor: str, dependent: str) -> tuple[dict, pd.DataFrame]:
    p = d.panel(freq)
    summary, path = ex.break_search(p.assign(semi_ret=p[factor]), p[dependent], seed=SEED)
    # break_search counts from the first row dated on or after the launch. The spec's launch row is the
    # first period lying wholly after it, which differs for the week that straddles the launch.
    launch = int(p["post"].to_numpy().argmax())
    offset = int(p.index.get_loc(summary["best_date"]) - launch)
    favoured = summary["p_value"] < 0.05 and abs(offset) <= WINDOW[freq]
    return {"status": "secondary", "freq": freq, "factor": factor, "dependent": dependent,
            "best_date": summary["best_date"].date(), "gamma_at_best": summary["gamma_at_best"],
            "sup_wald": summary["sup_wald"], "p": summary["p_value"], "obs_from_launch": offset,
            "wald_at_launch": path.at[p.index[launch], "wald"], "chatgpt_favoured": bool(favoured), "n": len(p),
            "start": p.index[0].date(), "end": p.index[-1].date()}, path


def segment_ssr(y: np.ndarray, X: np.ndarray, h: int) -> np.ndarray:
    """ssr[i, j]: least-squares SSR on rows i..j inclusive, inf if shorter than h."""
    T, k = X.shape
    X = X / np.linalg.norm(X, axis=0)
    y = y / np.linalg.norm(y)
    XX = np.concatenate([np.zeros((1, k, k)), np.cumsum(X[:, :, None] * X[:, None, :], axis=0)])
    Xy = np.concatenate([np.zeros((1, k)), np.cumsum(X * y[:, None], axis=0)])
    yy = np.r_[0.0, np.cumsum(y**2)]
    ssr = np.full((T, T), np.inf)
    for i in range(T - h + 1):
        ends = np.arange(i + h, T + 1)
        a, b = XX[ends] - XX[i], Xy[ends] - Xy[i]
        coef = np.linalg.solve(a, b[:, :, None])[:, :, 0]
        ssr[i, ends - 1] = yy[ends] - yy[i] - (coef * b).sum(axis=1)
    return ssr


def multiple_breaks(y: np.ndarray, X: np.ndarray, max_breaks: int = MAX_BREAKS, share: float = MIN_SHARE) -> pd.DataFrame:
    """Best partition for 0..max_breaks breaks. `breaks` lists the first row of each new segment.

    BIC counts every segment's coefficients and one parameter per break date.
    """
    T, k = X.shape
    h = int(np.ceil(share * T))
    ssr = segment_ssr(y, X, h)
    best, back = ssr[0].copy(), []  # best[j]: smallest SSR on rows 0..j with m breaks
    total = float(y @ y)
    rows = []
    for m in range(max_breaks + 1):
        if m:
            step = best[:-1, None] + ssr[1:, :]  # last segment starts at row s+1
            prev = step.argmin(axis=0)
            best = step[prev, np.arange(T)]
            back.append(prev + 1)
        breaks, j = [], T - 1
        for table in reversed(back):
            breaks.append(int(table[j]))
            j = table[j] - 1
        fitted = best[T - 1] * total
        rows.append({"n_breaks": m, "breaks": breaks[::-1], "ssr": fitted,
                     "bic": T * np.log(fitted / T) + ((m + 1) * k + m) * np.log(T)})
    out = pd.DataFrame(rows)
    out["chosen"] = out["bic"] == out["bic"].min()
    return out


def weekly_multiple() -> pd.DataFrame:
    p = d.panel("weekly")
    names = ["semi_ret", *CONTROLS]
    X = np.column_stack([np.ones(len(p)), p[names].to_numpy()])
    y = p["cu"].to_numpy()
    out = multiple_breaks(y, X)
    slopes = []
    for breaks in out["breaks"]:
        edges = [0, *breaks, len(p)]
        slopes.append("; ".join(f"{np.linalg.lstsq(X[a:b], y[a:b], rcond=None)[0][1]:+.3f}" for a, b in zip(edges, edges[1:])))
    out["break_dates"] = ["; ".join(str(p.index[i].date()) for i in b) for b in out["breaks"]]
    out["semi_slope_by_segment"] = slopes
    out.insert(0, "status", "secondary")
    return out.drop(columns="breaks").assign(freq="weekly", dependent="cu", n=len(p))


def plot(results: list[tuple[dict, pd.DataFrame]]) -> None:
    names = {"cu": "copper", "cu - basket4": "copper − four metals", "semi_ret": "semiconductors", "ndx_ret": "Nasdaq-100"}
    with mpl.rc_context(STYLE):
        fig = Figure(figsize=(6.6, 4.0), facecolor="white", layout="constrained")
        FigureCanvasAgg(fig)
        axes = fig.subplots(2, 2, sharex=True)
        for ax, (row, path) in zip(axes.flat, results):
            ax.spines[["top", "right"]].set_visible(False)
            ax.grid(axis="y", color=GRID, linewidth=0.5)
            ax.set_axisbelow(True)
            ax.plot(path.index, path["wald"], color=BLUE, linewidth=1.2)
            ax.axvline(pd.Timestamp(POST_DATE), color=INK_MUTED, linewidth=0.9, linestyle=(0, (5, 3)))
            top = pd.Timestamp(row["best_date"])
            ax.plot(top, row["sup_wald"], "o", color=ORANGE, markersize=6, markeredgecolor="white")
            ax.set_ylim(0, row["sup_wald"] * 1.3)
            # Keep the label clear of the launch line and the left edge.
            side = ("left" if (top - path.index[0]).days < 400 else
                    "right" if abs((top - pd.Timestamp(POST_DATE)).days) < 400 else "center")
            ax.annotate(f"{top.day} {top:%b %Y}, p = {row['p']:.2f}", (top, row["sup_wald"]),
                        xytext=({"left": 6, "right": -8, "center": 0}[side], 6),
                        textcoords="offset points", ha=side, fontsize=7)
            ax.set_title(f"{row['freq'].capitalize()}: {names[row['dependent']]} on {names[row['factor']]}", fontsize=8, loc="left")
            ax.xaxis.set_major_locator(YearLocator())
            ax.xaxis.set_major_formatter(DateFormatter("%Y"))
        axes[0, 0].annotate("ChatGPT", (pd.Timestamp(POST_DATE), 0.03), xycoords=("data", "axes fraction"), xytext=(3, 0),
                            textcoords="offset points", fontsize=7)
        fig.supylabel("Wald statistic for a break at each date", fontsize=8)
        fig.supxlabel("Candidate break date (year)", fontsize=8)
        _save(fig, FIGURES, "ext_breaks")


def _job(args):
    return single_break(*args)


def run() -> dict[str, pd.DataFrame]:
    with ProcessPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(_job, SEARCHES))
    out = {
        "breaks": pd.DataFrame([row for row, _ in results]),
        "break_paths": pd.concat([path.assign(freq=r["freq"], factor=r["factor"], dependent=r["dependent"])
                                  for r, path in results]).reset_index().assign(status="secondary"),
        "multiple_breaks": weekly_multiple(),
    }
    for name, table in out.items():
        table.to_csv(TABLES / f"ext_f4_{name}.csv", index=False)
    plot(results)
    return out
