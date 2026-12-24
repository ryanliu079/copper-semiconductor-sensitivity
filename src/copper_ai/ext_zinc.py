"""F5 of docs/EXTENSION_SPEC.md: why zinc's sensitivity changed, and whether zinc is a fair control.

Everything is association. Fundamentals describe the same period as the returns; none is a predictor.

The 99qihuo "SHFE stock" series is not one series. Checked on 2026-12-24 against SHFE's own weekly
file for every zinc date, it holds total weekly stocks except in the WARRANT windows below, where it
holds warrants only. Two totals differ slightly (2020-05-29 by 10 t, 2021-09-10 by 1,000 t). SHFE's
files after 14 November 2025 could not be reached, so later values are assumed to be warrants.
Changes across a switch are dropped, not patched.
"""
from pathlib import Path

import matplotlib as mpl
import numpy as np
import pandas as pd
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.dates import DateFormatter, YearLocator
from matplotlib.figure import Figure

from copper_ai import ext_data as d
from copper_ai import plots
from copper_ai.ext_stats import contrast, design, fit, wald, wild_p
from copper_ai.model import CONTROLS
from copper_ai.paths import FIGURES, POST_DATE, TABLES

FACTORS = {"semi": "Semiconductors", "xli": "XLI (industrials)", "pave": "PAVE (infrastructure)",
           "xlb": "XLB (materials)", "iyt": "IYT (transport)", "rsp": "RSP (equal-weight S&P 500)",
           "xme": "XME (metals and mining)"}
CHINA = {"infra": "China infrastructure", "property": "China property", "manuf": "China manufacturing"}
WARRANT = [("2021-12-03", "2021-12-31"), ("2022-03-04", "2022-04-01"), ("2022-07-08", "2022-07-08"),
           ("2022-07-22", "2022-07-29"), ("2022-11-04", "2022-12-02"), ("2024-03-08", "2100-01-01")]
STALE_DAYS = 10  # a stock figure older than this at an endpoint is not used (one week plus a holiday)
CANDIDATES = {"zn": "zn", "al": "al_ret", "pb": "pb_ret", "ni": "ni_ret", "sn": "sn_ret", "basket4": "basket4"}
MACRO = {"pmi": ("macro_china_pmi", "制造业-指数"), "iva": ("macro_china_industrial_value_added", "同比增长"),
         "ppi": ("macro_china_ppi", "当月同比增长")}


def _row(test: str, dependent: str, freq: str, res, term: str, status: str | None = None, **extra) -> dict:
    head = {"family": "F5", "test": test, "dependent": dependent, "freq": freq}
    if status:
        head["status"] = status
    return {**head, **contrast(res, {term: 1}), **extra}


def primary(p: pd.DataFrame) -> pd.DataFrame:
    """The five primary tests, zinc alone, daily."""
    y, rows = p["zn"], []
    for f in ("xli", "pave", "xlb"):
        rows.append(_row(f"{f} replaces semi", "zn", "daily", fit(y, design(p, [f"{f}_ret"])), f"{f}_ret_x_post"))
    race = fit(y, design(p, ["semi_ret", "xli_ret", "pave_ret", "xlb_ret"]))
    rows.append(_row("semi with xli, pave, xlb added", "zn", "daily", race, "semi_ret_x_post"))
    infra = fit(y, design(p, ["semi_ret", "infra_ret"]))
    rows.append(_row("china infrastructure added", "zn", "daily", infra, "infra_ret_x_post"))
    return pd.DataFrame(rows)


def factor_table(p: pd.DataFrame) -> pd.DataFrame:
    """Every factor for zinc and copper, with pre and post slopes. US factors replace semiconductors;
    Chinese indices are added to the main equation, as in the primary test."""
    rows = []
    for dep in ("zn", "cu"):
        for f in [*FACTORS, *CHINA]:
            names = [f"{f}_ret"] if f in FACTORS else ["semi_ret", f"{f}_ret"]
            res = fit(p[dep], design(p, names))
            term = f"{f}_ret"
            row = _row(f, dep, "daily", res, f"{term}_x_post", "secondary",
                       model="replaces semi" if f in FACTORS else "added to semi")
            pre, post = contrast(res, {term: 1}), contrast(res, {term: 1, f"{term}_x_post": 1})
            row |= {f"pre_{k}": pre[k] for k in ("estimate", "lower", "upper")}
            row |= {f"post_{k}": post[k] for k in ("estimate", "lower", "upper")}
            rows.append(row)
    return pd.DataFrame(rows)


def race_table(p: pd.DataFrame) -> pd.DataFrame:
    """All terms that change in the joint cyclical model, with variance inflation factors by regime."""
    names = ["semi_ret", "xli_ret", "pave_ret", "xlb_ret"]
    vif = {}
    for g, part in p.groupby("post"):
        corr = np.linalg.inv(np.corrcoef(part[[*names, *CONTROLS]].to_numpy().T))
        vif[g] = dict(zip([*names, *CONTROLS], np.diag(corr)))
    rows = []
    for dep in ("zn", "cu"):
        res = fit(p[dep], design(p, names))
        joint = wald(res, [f"{n}_x_post" for n in names])["p"]
        for n in [*names, "spx_ret"]:
            rows.append(_row(n, dep, "daily", res, f"{n}_x_post", "secondary", vif_pre=vif[0][n], vif_post=vif[1][n],
                             joint_p_four_factors=joint))
    return pd.DataFrame(rows)


def warrant(dates) -> np.ndarray:
    dates = pd.DatetimeIndex(dates)
    return np.logical_or.reduce([(dates >= a) & (dates <= b) for a, b in WARRANT])


def stock_ok(starts, ends, observed: pd.DatetimeIndex) -> np.ndarray:
    """True where both endpoints have a fresh stock figure of the same definition."""
    def last(x):
        pos = observed.searchsorted(pd.DatetimeIndex(x), side="right") - 1
        if (pos < 0).any():
            raise ValueError("no stock figure before the sample")
        return observed[pos]
    a, b = last(starts), last(ends)
    fresh = ((pd.DatetimeIndex(starts) - a).days <= STALE_DAYS) & ((pd.DatetimeIndex(ends) - b).days <= STALE_DAYS)
    return np.asarray(fresh & (warrant(a) == warrant(b)))


def fundamentals(w: pd.DataFrame) -> pd.DataFrame:
    """Weekly semiconductor change with and without zinc fundamentals, on identical rows."""
    lme_energy = ["lme_zn_ret", "ttf_ret", "wti_ret"]
    observed = d.read("shfestock_zn", "库存").dropna().index
    ok = stock_ok(w["start"], w.index, observed)
    sets = {"A: LME stocks, gas, oil": (w, lme_energy),
            "B: A plus SHFE stocks": (w[ok], [*lme_energy, "shfe_zn_ret"])}
    rows = []
    for name, (part, extra) in sets.items():
        part = part[part[extra].notna().all(axis=1)]
        for dep in ("zn", "zn - basket4"):
            base = None
            for label, added in (("without", []), ("with", extra)):
                X = design(part, ["semi_ret", *added])
                res = fit(part[dep], X, small=True)
                row = _row(name, dep, "weekly", res, "semi_ret_x_post", "secondary", fundamentals=label,
                           wild_p=wild_p(part[dep], X, {"semi_ret_x_post": 1}), rows_dropped=len(w) - len(part))
                if added:
                    row["shrinkage_pct"] = 100 * (1 - row["estimate"] / base)
                    row["added_terms_p"] = wald(res, [t for a in added for t in (a, f"{a}_x_post")])["p"]
                base = row["estimate"]
                rows.append(row)
    return pd.DataFrame(rows)


def fundamental_coefficients(w: pd.DataFrame) -> pd.DataFrame:
    """Slopes on the zinc fundamentals themselves (set A)."""
    names, rows = ["lme_zn_ret", "ttf_ret", "wti_ret"], []
    for dep in ("zn", "zn - basket4"):
        res = fit(w[dep], design(w, ["semi_ret", *names]), small=True)
        for n in names:
            rows.append(_row(n, dep, "weekly", res, n, "secondary", period="before"))
            rows.append(_row(n, dep, "weekly", res, f"{n}_x_post", "secondary", period="change"))
    return pd.DataFrame(rows)


def low_stock(w: pd.DataFrame) -> pd.DataFrame:
    """Does zinc's semiconductor slope differ when LME stocks at the start of the week are below their median?"""
    start = d.node_levels()["lme_zn"].reindex(pd.DatetimeIndex(w["start"])).to_numpy()
    low = (start < np.median(start)).astype(float)
    rows = []
    for dep in ("zn", "zn - basket4"):
        X = design(w, ["semi_ret"]).assign(low=low, semi_x_low=w["semi_ret"] * low)
        res = fit(w[dep], X, small=True)
        for term in ("semi_x_low", "semi_ret_x_post"):
            rows.append(_row(term, dep, "weekly", res, term, "secondary", wild_p=wild_p(w[dep], X, {term: 1}),
                             low_share_pre=low[w["post"] == 0].mean(), low_share_post=low[w["post"] == 1].mean()))
    return pd.DataFrame(rows)


def macro_levels(index: pd.DatetimeIndex) -> pd.DataFrame:
    """Chinese PMI, value added (y/y) and PPI (y/y) for each row's month. Blanks stay blank."""
    months = index.to_period("M").to_timestamp()
    return pd.DataFrame({k: d.read_monthly_cn(*v).reindex(months).to_numpy() for k, v in MACRO.items()}, index=index)


def macro_tests(m: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Monthly means before and after, and the semiconductor change with and without the macro series.

    Value added has no separate January or February figure, so those months are dropped from both sides.
    """
    full = m.join(macro_levels(m.index))
    levels = d.node_levels().loc[m.index]
    show = full[list(MACRO)].assign(lme_zinc_stock_t=levels["lme_zn"], ttf_eur_mwh=levels["ttf"], wti_usd_bbl=levels["wti"])
    means = pd.DataFrame({"mean_before": show[full.post == 0].mean(), "mean_after": show[full.post == 1].mean(),
                          "n_before": show[full.post == 0].count(), "n_after": show[full.post == 1].count()})
    means = means.assign(status="secondary").rename_axis("series").reset_index()

    part, rows = full.dropna(subset=list(MACRO)), []
    for dep in ("zn", "zn - basket4"):
        for label, added in (("without", []), ("with", list(MACRO))):
            X = design(part, ["semi_ret", *added])
            res = fit(part[dep], X, small=True)
            rows.append(_row("PMI, value added, PPI", dep, "monthly", res, "semi_ret_x_post", "secondary",
                             fundamentals=label, wild_p=wild_p(part[dep], X, {"semi_ret_x_post": 1}),
                             rows_dropped=len(full) - len(part)))
    return means, pd.DataFrame(rows)


def suitability(p: pd.DataFrame) -> pd.DataFrame:
    """The spec's three checks for each candidate control. Passing means no change was detected."""
    pre = p[p["post"] == 0]
    slopes = [f"{c}_x_post" for c in ("semi_ret", *CONTROLS)]
    rows = []
    for name, col in CANDIDATES.items():
        res = fit(p[col], design(p, ["semi_ret"]))
        w = wald(res, slopes)
        rows.append(_row("own semiconductor change", name, "daily", res, "semi_ret_x_post", "secondary",
                         corr_cu_pre=pre[col].corr(pre["cu"]), corr_cu_post=p[p.post == 1][col].corr(p[p.post == 1]["cu"]),
                         stable_slopes_wald=w["wald"], stable_slopes_p=w["p"]))
    out = pd.DataFrame(rows)
    floor = out.loc[out.dependent == "zn", "corr_cu_pre"].iloc[0] - 0.10
    out["own_change_includes_zero"] = (out.lower <= 0) & (out.upper >= 0)
    out["slopes_stable"] = out.stable_slopes_p >= 0.05
    out["correlation_ok"] = out.corr_cu_pre >= floor
    out["suitable"] = out.own_change_includes_zero & out.slopes_stable & out.correlation_ok
    return out


def copper_retest(panels: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Copper against each control at each horizon. Overlaps with F1 on purpose, as a cross-check."""
    rows = []
    for freq, p in panels.items():
        for dep in ("cu - zn", "cu - al", "cu - basket4", "cu - basket5"):
            X = design(p, ["semi_ret"])
            res = fit(p[dep], X, small=freq != "daily")
            rows.append(_row("copper against control", dep, freq, res, "semi_ret_x_post", "secondary",
                             wild_p=np.nan if freq == "daily" else wild_p(p[dep], X, {"semi_ret_x_post": 1})))
    return pd.DataFrame(rows)


# --- charts -----------------------------------------------------------------------------------

def _figure(width: float, height: float, **grid):
    fig = Figure(figsize=(width, height), facecolor="white", layout="constrained")
    FigureCanvasAgg(fig)
    axes = np.atleast_1d(fig.subplots(**grid))
    for ax in axes.flat:
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_axisbelow(True)
    return fig, axes


def _forest(ax, labels, groups) -> None:
    """groups: (label, colour, marker, offset, frame with estimate/lower/upper in label order)."""
    for name, colour, marker, off, df in groups:
        y = np.arange(len(labels)) + off
        ax.hlines(y, df["lower"], df["upper"], color=colour, linewidth=1.4)
        ax.plot(df["estimate"], y, marker, color=colour, markersize=5, markeredgecolor="white",
                markeredgewidth=0.6, label=name, linestyle="none")
    ax.set_yticks(range(len(labels)), labels)
    ax.tick_params(axis="y", length=0, labelcolor=plots.INK)
    ax.set_ylim(len(labels) - 0.5, -0.5)
    ax.grid(axis="x", color=plots.GRID, linewidth=0.5)
    ax.axvline(0, color=plots.INK_MUTED, linewidth=0.8, zorder=1.5)


def plot_factors(table: pd.DataFrame, out_dir: Path = FIGURES) -> Path:
    keys = [*FACTORS, *CHINA]
    with mpl.rc_context(plots.STYLE):
        fig, (ax,) = _figure(6.6, 3.7)
        groups = [(label, colour, marker, off, table[table.dependent == dep].set_index("test").loc[keys])
                  for label, dep, colour, marker, off in (("Zinc", "zn", plots.BLUE, "o", -0.16),
                                                          ("Copper", "cu", plots.ORANGE, "D", 0.16))]
        _forest(ax, [(FACTORS | CHINA)[k] for k in keys], groups)
        ax.set_xlabel("Change after 30 Nov 2022 (pct. points per 1% index move), 95% interval")
        ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncols=2, frameon=False)
        return plots._save(fig, out_dir, "ext_zinc_factors")


def plot_fundamentals(out_dir: Path = FIGURES) -> Path:
    levels = d.node_levels().loc["2018-01-01":]
    shfe = d.read("shfestock_zn", "库存").loc["2018-01-01":"2026-12-21"] / 1e3
    is_warrant = warrant(shfe.index)
    with mpl.rc_context(plots.STYLE):
        fig, axes = _figure(6.6, 5.0, nrows=3, sharex=True)
        axes[0].plot(levels.index, levels["lme_zn"] / 1e3, color=plots.BLUE, linewidth=1.3)
        axes[0].set_ylabel("LME zinc stocks\n(thousand t)")
        axes[1].plot(shfe.index, shfe.where(~is_warrant), color=plots.BLUE, linewidth=1.3, label="Total stocks")
        axes[1].plot(shfe.index, shfe.where(is_warrant), color=plots.ORANGE, linewidth=1.3, label="Warrants only")
        axes[1].set_ylabel("SHFE zinc stocks\n(thousand t)")
        axes[1].legend(loc="upper right", frameon=False, ncols=2, borderaxespad=0)
        axes[1].set_ylim(0, 1.18 * shfe.max())
        axes[2].plot(levels.index, levels["ttf"], color=plots.BLUE, linewidth=1.3)
        axes[2].set_ylabel("European gas, TTF\n(EUR per MWh)")
        for ax in axes:
            ax.set_ylim(bottom=0)
            ax.grid(axis="y", color=plots.GRID, linewidth=0.5)
            ax.axvline(pd.Timestamp(POST_DATE), color=plots.INK_MUTED, linewidth=0.9, linestyle=(0, (5, 3)))
        axes[0].annotate("ChatGPT launch", xy=(pd.Timestamp(POST_DATE), 1), xycoords=("data", "axes fraction"),
                         xytext=(0, 2), textcoords="offset points", ha="center", va="bottom", fontsize=7.5)
        axes[2].xaxis.set_major_locator(YearLocator())
        axes[2].xaxis.set_major_formatter(DateFormatter("%Y"))
        axes[2].set_xlabel("Date (year)")
        return plots._save(fig, out_dir, "ext_zinc_fundamentals")


def plot_controls(suit: pd.DataFrame, retest: pd.DataFrame, out_dir: Path = FIGURES) -> Path:
    names = {"zn": "Zinc", "al": "Aluminium", "pb": "Lead", "ni": "Nickel", "sn": "Tin", "basket4": "Four-metal basket"}
    deps = {"cu - zn": "Copper − zinc", "cu - al": "Copper − aluminium", "cu - basket4": "Copper − four metals",
            "cu - basket5": "Copper − five metals"}
    with mpl.rc_context(plots.STYLE):
        fig, (left, right) = _figure(6.6, 3.1, ncols=2)
        _forest(left, list(names.values()), [("Daily", plots.BLUE, "o", 0, suit.set_index("dependent").loc[list(names)])])
        left.set_title("Each control's own change (daily)", fontsize=8, loc="left", pad=20)
        styles = (("daily", plots.BLUE, "o", -0.24), ("weekly", plots.ORANGE, "D", 0), ("monthly", plots.INK_MUTED, "s", 0.24))
        _forest(right, list(deps.values()), [(f.capitalize(), c, m, o, retest[retest.freq == f].set_index("dependent").loc[list(deps)])
                                             for f, c, m, o in styles])
        right.set_title("Copper against each control", fontsize=8, loc="left", pad=20)
        right.legend(loc="lower left", bbox_to_anchor=(0, 0.99), ncols=3, frameon=False, borderaxespad=0, columnspacing=1,
                     handletextpad=0.2)
        fig.supxlabel("Change in semiconductor sensitivity (pct. points per 1%), 95% interval", fontsize=8)
        return plots._save(fig, out_dir, "ext_controls")


def run() -> dict[str, pd.DataFrame]:
    panels = {f: d.panel(f) for f in d.FREQS}
    p, w, m = panels.values()
    means, macro = macro_tests(m)
    out = {"primary": primary(p), "factors": factor_table(p), "joint_model": race_table(p),
           "fundamentals": fundamentals(w), "fundamental_slopes": fundamental_coefficients(w), "low_stock": low_stock(w),
           "macro_means": means, "macro": macro, "suitability": suitability(p), "copper_retest": copper_retest(panels)}
    for name, table in out.items():
        table.to_csv(TABLES / f"ext_f5_{name}.csv", index=False)
    plot_factors(out["factors"])
    plot_fundamentals()
    plot_controls(out["suitability"], out["copper_retest"])
    return out


if __name__ == "__main__":
    for name, table in run().items():
        print(f"\n== {name}\n{table.drop(columns=['family', 'start', 'end', 'lags', 'k'], errors='ignore').to_string()}")
