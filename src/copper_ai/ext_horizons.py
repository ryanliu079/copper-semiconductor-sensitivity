"""F1 (longer horizons) and F3 (delayed transmission) of docs/EXTENSION_SPEC.md."""
import matplotlib as mpl
import numpy as np
import pandas as pd

from copper_ai import ext_data as d
from copper_ai import ext_stats as s
from copper_ai.model import CONTROLS, MEANINGFUL, PLACEBO_DATES
from copper_ai.paths import FIGURES, POST_DATE, TABLES
from copper_ai.plots import BLUE, GRID, INK, INK_MUTED, ORANGE, STYLE, _new_axes, _save

PRIMARY = ("cu", "cu - basket4")
DEPENDENTS = ("cu", "cu - basket4", "cu - zn", "cu - al", "cu - basket5")
LABELS = {"cu": "Copper alone", "cu - basket4": "Copper − four metals", "cu - zn": "Copper − zinc",
          "cu - al": "Copper − aluminium", "cu - basket5": "Copper − five metals"}
GAMMA = {"semi_ret_x_post": 1.0}
NO_EQUITY = tuple(c for c in CONTROLS if c != "spx_ret")
LAGS = {"daily": 5, "weekly": 4}
DRAWS = 1999
BLOCK = 3


def estimate(y: pd.Series, X: pd.DataFrame, weights: dict[str, float], freq: str, **labels) -> dict:
    """One table row: labels, contrast fields and, below daily frequency, the wild bootstrap p-value."""
    row = {**labels, "freq": freq, **s.contrast(s.fit(y, X, small=freq != "daily"), weights)}
    row["wild_p"] = np.nan if freq == "daily" else s.wild_p(y, X, weights)
    return row


def slopes(p: pd.DataFrame, dep: str, freq: str, factor: str = "semi_ret", **design) -> list[dict]:
    """Change, pre-break slope and post-break slope on `factor` for one dependent."""
    X = s.design(p, [factor], **design)
    gamma = f"{factor}_x_post"
    contrasts = {"gamma": {gamma: 1.0}, "pre slope": {factor: 1.0}, "post slope": {factor: 1.0, gamma: 1.0}}
    return [estimate(p[dep], X, w, freq, quantity=name, dependent=dep) for name, w in contrasts.items()]


# --- F1 -------------------------------------------------------------------------------------------

def f1_all(panels: dict[str, pd.DataFrame]) -> pd.DataFrame:
    return pd.DataFrame([r for f, p in panels.items() for dep in DEPENDENTS for r in slopes(p, dep, f)])


def f1_primary(table: pd.DataFrame) -> pd.DataFrame:
    keep = table["quantity"].eq("gamma") & table["dependent"].isin(PRIMARY) & table["freq"].ne("daily")
    out = table[keep].drop(columns="quantity").copy()
    out.insert(0, "family", "F1")
    out.insert(1, "test", "gamma_SOX")
    return out


def f1_placebos(panels: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """False breaks on periods ending before the real one."""
    rows = []
    for f, p in panels.items():
        pre = p[p.index < pd.Timestamp(POST_DATE)]
        for cutoff in PLACEBO_DATES:
            X = s.design(pre, ["semi_ret"], post=d.post(pre, cutoff))
            rows += [estimate(pre[dep], X, GAMMA, f, dependent=dep, cutoff=cutoff) for dep in DEPENDENTS]
    out = pd.DataFrame(rows).assign(status="secondary")
    return out[["dependent", "freq", "cutoff", *[c for c in out if c not in ("dependent", "freq", "cutoff")]]]


def f1_variants(panels: dict[str, pd.DataFrame], wednesday: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for dep in DEPENDENTS:
        for f, p in panels.items():
            rows += [{"variant": "no S&P 500", **r} for r in slopes(p, dep, f, controls=NO_EQUITY)]
        rows += [{"variant": "only SOX and S&P interacted", **r}
                 for r in slopes(panels["monthly"], dep, "monthly", interact=["semi_ret", "spx_ret"])]
        rows += [{"variant": "weeks end Wednesday", **r} for r in slopes(wednesday, dep, "weekly")]
    return pd.DataFrame(rows).assign(status="secondary")


def month_moments(p: pd.DataFrame, deps, months: pd.PeriodIndex) -> dict[int, tuple[np.ndarray, np.ndarray]]:
    """X'X and X'Y of each calendar month (by period end), separately for post = 0 and post = 1.

    With every regressor interacted, the pooled equation is two separate regressions, so
    these sums are all a resampled estimate needs.
    """
    X = np.column_stack([np.ones(len(p)), p[["semi_ret", *CONTROLS]].to_numpy()])
    Y = p[list(deps)].to_numpy()
    at = months.get_indexer(p.index.to_period("M"))
    if (at < 0).any():
        raise ValueError("row outside the resampled months")
    out = {}
    for regime in (0, 1):
        w = (p["post"].to_numpy() == regime).astype(float)
        XX, XY = np.zeros((len(months), X.shape[1], X.shape[1])), np.zeros((len(months), X.shape[1], Y.shape[1]))
        np.add.at(XX, at, np.einsum("t,ti,tj->tij", w, X, X))
        np.add.at(XY, at, np.einsum("t,ti,tj->tij", w, X, Y))
        out[regime] = XX, XY
    return out


def block_counts(n_pre: int, n_post: int, draws: int, rng: np.random.Generator, block: int = BLOCK) -> np.ndarray:
    """How often each month is drawn: overlapping blocks within each side of the break, cut to its length."""
    out = np.zeros((draws, n_pre + n_post))
    for first, n in ((0, n_pre), (n_pre, n_post)):
        for i in range(draws):
            starts = rng.integers(0, n - block + 1, size=-(-n // block))
            picked = (starts[:, None] + np.arange(block)).ravel()[:n]
            out[i, first:first + n] = np.bincount(picked, minlength=n)
    return out


def horizon_draws(panels: dict[str, pd.DataFrame], deps=DEPENDENTS, draws: int = DRAWS, seed: int = s.SEED) -> dict:
    """{freq: (point, draws)}, each holding pre and post slopes by dependent: [..., regime, dependent].

    One set of month draws serves every frequency, so differences keep their dependence.
    """
    months = pd.period_range(min(p.index[0] for p in panels.values()).to_period("M"),
                             max(p.index[-1] for p in panels.values()).to_period("M"), freq="M")
    n_pre = int((months <= pd.Period(POST_DATE, "M")).sum())
    counts = block_counts(n_pre, len(months) - n_pre, draws, np.random.default_rng(seed))
    counts = np.vstack([np.ones(len(months)), counts])  # row 0 is the data
    out = {}
    for f, p in panels.items():
        moments = month_moments(p, deps, months)
        coef = [np.linalg.solve(np.einsum("dm,mij->dij", counts, XX), np.einsum("dm,mij->dij", counts, XY))[:, 1]
                for XX, XY in (moments[0], moments[1])]
        both = np.stack(coef, axis=1)
        out[f] = both[0], both[1:]
    return out


def horizon_differences(panels: dict[str, pd.DataFrame], draws: int = DRAWS) -> pd.DataFrame:
    est = horizon_draws(panels, draws=draws)
    rows = []
    for f in ("weekly", "monthly"):
        for quantity, pick in (("gamma", lambda a: a[..., 1, :] - a[..., 0, :]), ("post slope", lambda a: a[..., 1, :])):
            point = pick(est[f][0]) - pick(est["daily"][0])
            sims = pick(est[f][1]) - pick(est["daily"][1])
            lower, upper = np.percentile(sims, [2.5, 97.5], axis=0)
            rows += [{"quantity": quantity, "dependent": dep, "comparison": f"{f} - daily", "estimate": point[j],
                      "lower": lower[j], "upper": upper[j], "se": sims[:, j].std(ddof=1), "draws": draws,
                      "status": "secondary"} for j, dep in enumerate(DEPENDENTS)]
    return pd.DataFrame(rows)


# --- F3 -------------------------------------------------------------------------------------------

def lagged(p: pd.DataFrame, lags: int, lead: bool = False) -> tuple[pd.DataFrame, list[str], list[str]]:
    """Add semiconductor and S&P 500 lags (previous retained rows). Returns rows with all of them, and the names."""
    q = p.copy()
    semi, spx = ["semi_ret"], []
    for j in range(1, lags + 1):
        q[f"semi_lag{j}"], q[f"spx_lag{j}"] = p["semi_ret"].shift(j), p["spx_ret"].shift(j)
        semi.append(f"semi_lag{j}")
        spx.append(f"spx_lag{j}")
    if lead:
        q["semi_lead1"], q["spx_lead1"] = p["semi_next"], p["spx_next"]  # see ext_data.panel
    q = q.dropna(subset=semi + spx + (["semi_lead1"] if lead else []))
    return q, semi, spx


def f3(panels: dict[str, pd.DataFrame], lags: dict[str, int] = LAGS) -> dict[str, pd.DataFrame]:
    primary, secondary, joint = [], [], []
    for f, J in lags.items():
        q, semi, spx = lagged(panels[f], J)
        led, _, _ = lagged(panels[f], J, lead=True)
        for dep in PRIMARY:
            X, y = s.design(q, semi + spx), q[dep]
            change = {f"{c}_x_post": 1.0 for c in semi}
            primary.append(estimate(y, X, change, f, family="F3", test=f"cumulative change, lags 0-{J}", dependent=dep))
            contrasts = {"cumulative pre slope": {c: 1.0 for c in semi},
                         "cumulative post slope": {**{c: 1.0 for c in semi}, **change}}
            for j, c in enumerate(semi):
                contrasts[f"lag {j} pre slope"] = {c: 1.0}
                contrasts[f"lag {j} change"] = {f"{c}_x_post": 1.0}
                contrasts[f"lag {j} post slope"] = {c: 1.0, f"{c}_x_post": 1.0}
            secondary += [estimate(y, X, w, f, quantity=k, dependent=dep) for k, w in contrasts.items()]
            res = s.fit(y, X, small=f != "daily")
            joint.append({"test": f"lags 1-{J}: all semiconductor interactions zero", "dependent": dep, "freq": f,
                          **s.wald(res, [f"{c}_x_post" for c in semi[1:]]), "n": int(res.nobs), "status": "secondary"})
            XL = s.design(led, ["semi_lead1", *semi, *spx])
            lead = {"lead 1 pre slope": {"semi_lead1": 1.0}, "lead 1 change": {"semi_lead1_x_post": 1.0},
                    "lead 1 post slope": {"semi_lead1": 1.0, "semi_lead1_x_post": 1.0}}
            secondary += [estimate(led[dep], XL, w, f, quantity=k, dependent=dep) for k, w in lead.items()]
    return {"ext_f3_primary": pd.DataFrame(primary), "ext_f3_lags": pd.DataFrame(secondary).assign(status="secondary"),
            "ext_f3_joint": pd.DataFrame(joint)}


# --- Figures --------------------------------------------------------------------------------------

FREQ_COLOURS = {"daily": INK_MUTED, "weekly": BLUE, "monthly": ORANGE}
FREQ_MARKERS = {"daily": "o", "weekly": "s", "monthly": "D"}


def plot_horizons(table: pd.DataFrame, out_dir=FIGURES) -> None:
    g = table[table["quantity"] == "gamma"].set_index(["dependent", "freq"])
    with mpl.rc_context(STYLE):
        fig, ax = _new_axes()
        fig.set_size_inches(6.6, 3.5)
        ax.grid(axis="y", visible=False)
        ax.grid(axis="x", color=GRID, linewidth=0.5)
        for i, dep in enumerate(DEPENDENTS):
            for j, f in enumerate(d.FREQS):
                r, y = g.loc[(dep, f)], i + (j - 1) * 0.24
                ax.plot([r["lower"], r["upper"]], [y, y], color=FREQ_COLOURS[f], linewidth=1.6)
                ax.plot(r["estimate"], y, FREQ_MARKERS[f], color=FREQ_COLOURS[f], markersize=5,
                        label=f.capitalize() if i == 0 else None)
        ax.set_yticks(range(len(DEPENDENTS)), [LABELS[k] for k in DEPENDENTS])
        ax.tick_params(axis="y", length=0, labelcolor=INK)
        ax.invert_yaxis()
        ax.axvline(0, color=INK_MUTED, linewidth=0.8, zorder=1.5)
        ax.axvline(MEANINGFUL, color=INK, linewidth=0.9, linestyle=(0, (5, 3)), zorder=1.5)
        ax.annotate(f"Meaningful rise: {MEANINGFUL:g}", xy=(MEANINGFUL, 1), xycoords=("data", "axes fraction"),
                    xytext=(0, 2), textcoords="offset points", ha="center", va="bottom", fontsize=7.5)
        ax.legend(loc="lower left", bbox_to_anchor=(0, 1.07), ncols=3, frameon=False, borderaxespad=0)
        ax.set_xlabel("Change in semiconductor sensitivity after 30 Nov 2022, with 95% interval\n"
                      "(pct. points per 1% semiconductor return)")
        _save(fig, out_dir, "ext_horizons")


def plot_lags(table: pd.DataFrame, out_dir=FIGURES) -> None:
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    with mpl.rc_context(STYLE):
        fig = Figure(figsize=(6.6, 4.4), facecolor="white", layout="constrained")
        FigureCanvasAgg(fig)
        axes = fig.subplots(2, 2, sharey="col")
        for col, (f, J) in enumerate(LAGS.items()):
            for row, dep in enumerate(PRIMARY):
                ax = axes[row, col]
                ax.spines[["top", "right"]].set_visible(False)
                ax.grid(axis="y", color=GRID, linewidth=0.5)
                ax.set_axisbelow(True)
                part = table[(table["freq"] == f) & (table["dependent"] == dep)].set_index("quantity")
                for shift, name, colour, mark in ((-0.12, "pre slope", INK_MUTED, "o"), (0.12, "post slope", BLUE, "s")):
                    r = part.loc[["lead 1 " + name] + [f"lag {j} {name}" for j in range(J + 1)]]
                    x = np.arange(-1, J + 1) + shift
                    ax.vlines(x, r["lower"], r["upper"], color=colour, linewidth=1.4)
                    ax.plot(x, r["estimate"], mark, color=colour, markersize=4.5, label=f"{name.split()[0].capitalize()}-ChatGPT")
                ax.axhline(0, color=INK_MUTED, linewidth=0.8, zorder=1.5)
                ax.set_xticks(range(-1, J + 1), ["Lead 1", *map(str, range(J + 1))])
                ax.set_title(f"{LABELS[dep]}, {f}", fontsize=8, loc="left")
                if row == 1:
                    ax.set_xlabel(f"Semiconductor return lagged by ({'observations' if f == 'daily' else 'weeks'})")
        fig.supylabel("Slope (pct. points per 1% semiconductor return)", fontsize=8)
        fig.legend(*axes[0, 0].get_legend_handles_labels(), loc="outside upper left", ncols=2, frameon=False)
        _save(fig, out_dir, "ext_lags")


def run() -> dict[str, pd.DataFrame]:
    panels = {f: d.panel(f) for f in d.FREQS}
    every = f1_all(panels)
    out = {
        "ext_f1_primary": f1_primary(every),
        "ext_f1_all": every.assign(status=np.where(
            every["quantity"].eq("gamma") & every["dependent"].isin(PRIMARY) & every["freq"].ne("daily"),
            "primary", "secondary")),
        "ext_f1_placebos": f1_placebos(panels),
        "ext_f1_variants": f1_variants(panels, d.panel("weekly", weekday=2)),
        "ext_f1_horizon_differences": horizon_differences(panels),
        **f3(panels),
    }
    for name, table in out.items():
        table.to_csv(TABLES / f"{name}.csv", index=False)
    plot_horizons(every)
    plot_lags(out["ext_f3_lags"])
    return out
