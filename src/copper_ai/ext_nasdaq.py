"""F2 of docs/EXTENSION_SPEC.md: semiconductor, technology or whole-market exposure."""
import matplotlib as mpl
import numpy as np
import pandas as pd
import statsmodels.api as sm
from matplotlib.dates import DateFormatter, YearLocator
from matplotlib.ticker import FixedLocator, NullFormatter, NullLocator, ScalarFormatter

from copper_ai import ext_data as d
from copper_ai import ext_stats as s
from copper_ai.ext_horizons import NO_EQUITY, PRIMARY, estimate
from copper_ai.model import CONTROLS
from copper_ai.panel import load_us_levels
from copper_ai.paths import FIGURES, TABLES
from copper_ai.plots import STYLE, _finish, _legend, _new_axes

WINDOW = 252
NAMES = {"semi_ret": "SOX", "ndx_ret": "NDX", "comp_ret": "COMP", "spx_ret": "SPX"}
MODELS = {"N1": ["ndx_ret"], "N2": ["semi_ret", "ndx_ret"], "N1 Composite": ["comp_ret"],
          "N2 Composite": ["semi_ret", "comp_ret"]}
LOOK = {  # one look per series in every figure
    "Copper": ("#f47230", "-"), "Zinc": ("#8f1d5a", "-"), "Semiconductors": ("#257de0", "-"),
    "Nasdaq-100": ("#00b894", "-"), "Nasdaq Composite": ("#191919", (0, (3, 2))), "S&P 500": ("#666666", (0, (1, 1))),
}


def exposures(p: pd.DataFrame, freq: str) -> pd.DataFrame:
    """Change, pre and post slope of every equity factor in N1 and N2 and their Composite versions."""
    rows = []
    for dep in PRIMARY:
        for model, factors in MODELS.items():
            X = s.design(p, factors)
            for c in [*factors, "spx_ret"]:
                g = f"{c}_x_post"
                for name, w in {"gamma": {g: 1.0}, "pre slope": {c: 1.0}, "post slope": {c: 1.0, g: 1.0}}.items():
                    rows.append(estimate(p[dep], X, w, freq, model=model, factor=NAMES[c], quantity=name, dependent=dep))
    return pd.DataFrame(rows)


def primary(table: pd.DataFrame) -> pd.DataFrame:
    keep = (table["quantity"].eq("gamma") & table["freq"].eq("daily") & table["model"].isin(["N1", "N2"])
            & table["factor"].ne("SPX"))
    out = table[keep]
    out = out.assign(family="F2", test=out["model"] + " gamma_" + out["factor"]).drop(columns=["model", "factor", "quantity"])
    return out[["family", "test", *[c for c in out if c not in ("family", "test")]]]


def gross(p: pd.DataFrame, freq: str) -> pd.DataFrame:
    """Exposure to one index at a time, with no other equity index except the CSI 300 control."""
    rows = []
    for dep in PRIMARY:
        for c, label in NAMES.items():
            X, g = s.design(p, [c], controls=NO_EQUITY), f"{c}_x_post"
            for name, w in {"gamma": {g: 1.0}, "pre slope": {c: 1.0}, "post slope": {c: 1.0, g: 1.0}}.items():
                rows.append(estimate(p[dep], X, w, freq, factor=label, quantity=name, dependent=dep))
    return pd.DataFrame(rows).assign(status="secondary")


def joint_equity(p: pd.DataFrame, freq: str) -> pd.DataFrame:
    """Wald tests that every equity interaction in a model is zero."""
    rows = []
    for dep in PRIMARY:
        for model, factors in MODELS.items():
            res = s.fit(p[dep], s.design(p, factors), small=freq != "daily")
            names = [f"{c}_x_post" for c in [*factors, "spx_ret"]]
            rows.append({"model": model, "dependent": dep, "freq": freq, **s.wald(res, names), "n": int(res.nobs),
                         "status": "secondary"})
    return pd.DataFrame(rows)


def vif(X: pd.DataFrame) -> pd.Series:
    """Variance inflation factors: the diagonal of the inverse correlation matrix."""
    return pd.Series(np.diag(np.linalg.inv(np.corrcoef(X.to_numpy(), rowvar=False))), index=X.columns)


def condition_number(X: pd.DataFrame) -> float:
    """Of the regressors plus a constant, each scaled to unit length."""
    Z = np.column_stack([np.ones(len(X)), X.to_numpy()])
    return float(np.linalg.cond(Z / np.linalg.norm(Z, axis=0)))


def collinearity(p: pd.DataFrame, freq: str) -> pd.DataFrame:
    rows = []
    for regime, part in (("pre", p[p["post"] == 0]), ("post", p[p["post"] == 1])):
        corr = part[list(NAMES)].corr()
        rows += [{"regime": regime, "model": "", "measure": "correlation", "item": f"{NAMES[a]} and {NAMES[b]}",
                  "value": corr.loc[a, b]} for i, a in enumerate(NAMES) for b in list(NAMES)[i + 1:]]
        for model, factors in {"SPEC": ["semi_ret"], **MODELS}.items():
            X = part[[*factors, *CONTROLS]]
            rows += [{"regime": regime, "model": model, "measure": "VIF", "item": NAMES.get(c, c), "value": v}
                     for c, v in vif(X).items()]
            rows.append({"regime": regime, "model": model, "measure": "condition number", "item": "all regressors",
                         "value": condition_number(X)})
    return pd.DataFrame(rows).assign(freq=freq, status="secondary")


def rolling(p: pd.DataFrame, window: int = WINDOW) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Copper's rolling correlation with each index, and its slope on SOX and on NDX (own regressions, SPEC controls)."""
    corr = pd.DataFrame({NAMES[c]: p["cu"].rolling(window).corr(p[c]) for c in NAMES}).dropna()
    rows = []
    for c in ("semi_ret", "ndx_ret"):
        X = sm.add_constant(p[[c, *CONTROLS]])
        for end in range(window, len(p) + 1):
            part = slice(end - window, end)
            r = s.contrast(s.fit(p["cu"].iloc[part], X.iloc[part]), {c: 1.0})
            rows.append({"date": p.index[end - 1], "factor": NAMES[c], **{k: r[k] for k in ("estimate", "se", "lower", "upper")}})
    return corr, pd.DataFrame(rows)


def price_paths() -> pd.DataFrame:
    """2 January 2018 = 100. Metals: cumulative same-contract SHFE returns. Indices: price levels on US dates."""
    base = pd.Timestamp("2018-01-02")
    daily = d.shfe_daily()
    metals = np.exp(daily[["cu_ret", "zn_ret"]].loc[base:].cumsum().sub(daily.loc[base, ["cu_ret", "zn_ret"]])) * 100
    us = load_us_levels()
    levels = pd.DataFrame({"Semiconductors": us["semi"], "Nasdaq-100": d.read("fred_NASDAQ100"),
                           "Nasdaq Composite": d.read("fred_NASDAQCOM")}).loc[base:daily.index[-1]]
    return metals.set_axis(["Copper", "Zinc"], axis=1).join(levels / levels.loc[base] * 100, how="outer").rename_axis("date")


def _wide(width: float, height: float):
    fig, ax = _new_axes()
    fig.set_size_inches(width, height)
    return fig, ax


def plot_prices(paths: pd.DataFrame, out_dir=FIGURES) -> None:
    with mpl.rc_context(STYLE):
        fig, ax = _wide(6.6, 3.6)
        for name in ("Semiconductors", "Nasdaq-100", "Nasdaq Composite", "Copper", "Zinc"):
            line = paths[name].dropna()
            colour, style = LOOK[name]
            ax.plot(line.index, line, color=colour, linestyle=style, linewidth=1.3, label=name)
        ax.set_yscale("log")
        top = paths.max().max()
        ax.yaxis.set_major_locator(FixedLocator([t for t in (50, 100, 200, 400, 800, 1600) if t < 1.3 * top]))
        ax.yaxis.set_minor_locator(NullLocator())
        ax.yaxis.set_major_formatter(ScalarFormatter())
        ax.yaxis.set_minor_formatter(NullFormatter())
        ax.set_ylabel("2 January 2018 = 100 (log scale)")
        ax.set_xlabel("Year. Metals: cumulative same-contract SHFE futures returns in yuan. Equities: index levels in dollars.")
        _legend(ax, ncols=5)
        _finish_log(fig, ax, out_dir, "ext_prices")


def _finish_log(fig, ax, out_dir, name) -> None:
    """plots._finish draws a zero line, which a log axis cannot show; put the reference at 100 instead."""
    drawn = ax.axhline
    ax.axhline = lambda y, **kw: drawn(100, **kw)
    _finish(fig, ax, out_dir, name)


def plot_correlations(corr: pd.DataFrame, out_dir=FIGURES) -> None:
    names = {"SOX": "Semiconductors", "NDX": "Nasdaq-100", "COMP": "Nasdaq Composite", "SPX": "S&P 500"}
    with mpl.rc_context(STYLE):
        fig, ax = _wide(6.6, 3.0)
        for c, label in names.items():
            colour, style = LOOK[label]
            ax.plot(corr.index, corr[c], color=colour, linestyle=style, linewidth=1.3, label=label)
        ax.set_ylabel("Correlation with SHFE copper returns\n(−1 to 1, 252 observations)")
        ax.set_xlabel("Window end date (year)")
        _legend(ax, ncols=4)
        _finish(fig, ax, out_dir, "ext_rolling_correlation")


def plot_sensitivity(roll: pd.DataFrame, out_dir=FIGURES) -> None:
    with mpl.rc_context(STYLE):
        fig, ax = _wide(6.6, 3.0)
        for c, label in (("SOX", "Semiconductors"), ("NDX", "Nasdaq-100")):
            r, colour = roll[roll["factor"] == c].set_index("date"), LOOK[label][0]
            ax.fill_between(r.index, r["lower"], r["upper"], color=colour, alpha=0.15, linewidth=0)
            ax.plot(r.index, r["estimate"], color=colour, linewidth=1.4, label=f"{label} (band: 95% interval)")
        ax.set_ylabel("Copper return (pct. points)\nper 1% index return")
        ax.set_xlabel("Window end date (year). Each index in its own regression, S&P 500 and other controls included.")
        _legend(ax, ncols=2)
        _finish(fig, ax, out_dir, "ext_rolling_sensitivity")


def run() -> dict[str, pd.DataFrame]:
    panels = {f: d.panel(f) for f in ("daily", "weekly")}
    every = pd.concat([exposures(p, f) for f, p in panels.items()], ignore_index=True)
    is_primary = (every["quantity"].eq("gamma") & every["freq"].eq("daily") & every["model"].isin(["N1", "N2"])
                  & every["factor"].ne("SPX"))
    corr, roll = rolling(panels["daily"])
    out = {
        "ext_f2_primary": primary(every),
        "ext_f2_all": every.assign(status=np.where(is_primary, "primary", "secondary")),
        "ext_f2_gross": pd.concat([gross(p, f) for f, p in panels.items()], ignore_index=True),
        "ext_f2_joint": pd.concat([joint_equity(p, f) for f, p in panels.items()], ignore_index=True),
        "ext_f2_collinearity": pd.concat([collinearity(p, f) for f, p in panels.items()], ignore_index=True),
        "ext_f2_rolling_correlation": corr.reset_index().assign(status="secondary"),
        "ext_f2_rolling_sensitivity": roll.assign(status="secondary"),
    }
    for name, table in out.items():
        table.to_csv(TABLES / f"{name}.csv", index=False)
    plot_prices(price_paths())
    plot_correlations(corr)
    plot_sensitivity(roll)
    return out
