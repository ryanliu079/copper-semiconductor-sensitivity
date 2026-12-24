"""F4 of docs/EXTENSION_SPEC.md: do copper and technology indices share a long-run relationship?

Monthly averages from May 1994 (the first month is partial: the SOX starts on 4 May).
Weekly levels for 2018-2026 cumulate same-contract SHFE returns, so they include roll yield;
LME 3-month copper is the check on prices themselves.
"""
import warnings

import matplotlib as mpl
import numpy as np
import pandas as pd
import statsmodels.api as sm
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from scipy.linalg import eigh
from scipy.signal import lfilter
from statsmodels.tools.sm_exceptions import InterpolationWarning
from statsmodels.tsa.ar_model import AutoReg, ar_select_order
from statsmodels.tsa.stattools import adfuller, coint, kpss, zivot_andrews
from statsmodels.tsa.vector_ar.vecm import select_order

from copper_ai import ext_data as d
from copper_ai.model import nw_lags
from copper_ai.paths import FIGURES, POST_DATE, TABLES
from copper_ai.plots import BLUE, GRID, INK, INK_MUTED, ORANGE, STYLE, _save

SEED = 20261224
FIRST_MONTH, LAST_MONTH = "1994-05-01", "2026-11-01"
INDICES = {"semi": "SOX", "comp": "Nasdaq Composite"}
TRIM = 0.15
GH_DRAWS = 999
RW_DRAWS = 5000
JOHANSEN_5PCT = (15.4943, 3.8415)  # two series, constant (MacKinnon, Haug and Michelis 1999)
GH_MODELS = {"C": "level shift", "C/S": "level and slope shift", "C/T": "level shift, common trend"}


# ---------- levels ----------

def monthly_levels() -> pd.DataFrame:
    """Log monthly averages, nominal; *_real columns are deflated by US CPI."""
    cols = {
        "cu": d.read("fred_PCOPPUSDM"), "zn": d.read("fred_PZINCUSDM"), "al": d.read("fred_PALUMUSDM"),
        "semi": d.read("yahoo_idxSOX", "Close").resample("MS").mean(),
        "comp": d.read("fred_NASDAQCOM").resample("MS").mean(),
    }
    out = np.log(pd.DataFrame(cols).loc[FIRST_MONTH:LAST_MONTH])
    cpi = np.log(d.read("fred_CPIAUCSL")).loc[FIRST_MONTH:LAST_MONTH]
    if cpi.isna().sum() > 1:
        raise ValueError("more than one blank CPI month")
    cpi = cpi.interpolate()  # one blank month, only in the deflated check
    for c in list(cols):
        out[f"{c}_real"] = out[c] - cpi
    if out.isna().any(axis=None) or len(out) != len(pd.date_range(FIRST_MONTH, LAST_MONTH, freq="MS")):
        raise ValueError("gap in the monthly levels")
    return out


def weekly_levels() -> pd.DataFrame:
    """Log levels at weekly endpoints. SHFE metals are cumulative returns; LME is the last price before the date."""
    p = d.panel("weekly")
    dates = pd.DatetimeIndex([p["start"].iloc[0], *p.index])
    nodes = d.node_levels().loc[dates]
    out = np.log(nodes[["semi", "comp"]])
    cumulative = d.shfe_daily().cumsum()
    for m in ("cu", "zn", "al"):
        out[m] = cumulative.loc[dates, f"{m}_ret"]
    out["cu_lme"] = np.log(d.last_before(d.lme("cu")["three_month"], dates, same_day=False))
    if out.isna().any(axis=None):
        raise ValueError("gap in the weekly levels")
    return out


# ---------- order of integration ----------

def integration(levels: pd.DataFrame) -> pd.DataFrame:
    """ADF and KPSS p-values in levels and differences, Zivot-Andrews in levels, and the I(1) decision."""
    rows = {}
    for name, x in levels.items():
        row = {}
        for form, s in (("level", x), ("diff", x.diff().dropna())):
            for trend in ("c", "ct"):
                row[f"adf_{form}_{trend}_p"] = adfuller(s, regression=trend, autolag="AIC", result_object=False)[1]
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", InterpolationWarning)  # p is capped at 0.01 and 0.10
                    row[f"kpss_{form}_{trend}_p"] = kpss(s, regression=trend, nlags="auto", result_object=False)[1]
        za = zivot_andrews(x.to_numpy(), regression="ct", autolag="AIC")
        row |= {"za_stat": za[0], "za_p": za[1], "za_break": x.index[za[4]].date()}
        row["is_i1"] = row["adf_level_ct_p"] >= 0.05 and row["adf_diff_c_p"] < 0.05
        row |= {"n": len(x), "start": x.index[0].date(), "end": x.index[-1].date()}
        rows[name] = row
    return pd.DataFrame.from_dict(rows, orient="index").rename_axis("series")


# ---------- cointegration ----------

def engle_granger(y: pd.Series, x: pd.Series, trend: str = "ct") -> dict:
    stat, p, crit = coint(y, x, trend=trend, autolag="aic")
    return {"statistic": float(stat), "p": float(p), "crit_5pct": float(crit[1]), "n": len(y),
            "start": y.index[0].date(), "end": y.index[-1].date()}


def error_correction(y: pd.Series, x: pd.Series, trend: str) -> dict:
    """Two-step error-correction speed of y, one lag of each difference, HAC errors."""
    X = pd.DataFrame({"const": 1.0, "x": x})
    if trend == "ct":
        X["t"] = np.arange(len(x), dtype=float)
    gap = sm.OLS(y, X).fit().resid
    Z = pd.DataFrame({"const": 1.0, "gap": gap.shift(), "dy": y.diff().shift(), "dx": x.diff().shift()}).iloc[2:]
    res = sm.OLS(y.diff().iloc[2:], Z).fit(cov_type="HAC", cov_kwds={"maxlags": nw_lags(len(Z))})
    return {"ecm_speed": res.params["gap"], "ecm_se": res.bse["gap"]}


def _trace(levels: np.ndarray, lags: int) -> np.ndarray:
    """Johansen trace statistics (null of 0, 1, ... relations), unrestricted constant.

    Written out because statsmodels 0.15 coint_johansen pairs each change with the same-date level,
    not the previous one, when lags = 0. The two agree for lags >= 1.
    """
    d = np.diff(levels, axis=0)
    T = len(d) - lags
    Z = np.column_stack([np.ones(T), *(d[lags - j : len(d) - j] for j in range(1, lags + 1))])
    R0, R1 = (a - Z @ np.linalg.lstsq(Z, a, rcond=None)[0] for a in (d[lags:], levels[lags:-1]))
    S01 = R0.T @ R1
    roots = eigh(S01.T @ np.linalg.solve(R0.T @ R0, S01), R1.T @ R1, eigvals_only=True)[::-1]
    return -T * np.cumsum(np.log(1 - roots)[::-1])[::-1]


def johansen(pair: pd.DataFrame) -> dict:
    """Trace test for no cointegration, constant in the model, BIC lags."""
    lags = int(select_order(pair.to_numpy(), maxlags=12, deterministic="co").bic)
    stat = _trace(pair.to_numpy(), lags)
    return {"statistic": stat[0], "crit_5pct": JOHANSEN_5PCT[0], "rank1_statistic": stat[1], "rank1_crit_5pct": JOHANSEN_5PCT[1],
            "lags": lags, "n": len(pair), "start": pair.index[0].date(), "end": pair.index[-1].date()}


# ---------- Gregory-Hansen ----------

def _adf_t(resid: np.ndarray, k: int) -> np.ndarray:
    """ADF t statistics (no constant, k lags) for each column of resid."""
    dy = np.diff(resid, axis=0)
    Y = dy[k:]
    X = np.stack([resid[k:-1], *(dy[k - j : -j] for j in range(1, k + 1))])  # regressors x time x series
    XX = np.einsum("its,jts->sij", X, X)
    Xy = np.einsum("its,ts->si", X, Y)
    inv = np.linalg.inv(XX)
    b = np.einsum("sij,sj->si", inv, Xy)
    s2 = ((Y**2).sum(axis=0) - (b * Xy).sum(axis=1)) / (len(Y) - k - 1)
    return b[:, 0] / np.sqrt(s2 * inv[:, 0, 0])


def _resid_on_break(Y: np.ndarray, X: np.ndarray, at: int, model: str) -> np.ndarray:
    """Residuals of each column of Y on its own column of X with a shift from row `at`."""
    T = len(Y)
    step = (np.arange(T) >= at).astype(float)
    common = [np.ones(T), step] + ([np.arange(T, dtype=float)] if model == "C/T" else [])
    Q = np.linalg.qr(np.column_stack(common))[0]
    sweep = lambda a: a - Q @ (Q.T @ a)  # noqa: E731
    e, x = sweep(Y), sweep(X)
    if model != "C/S":
        return e - x * (x * e).sum(axis=0) / (x * x).sum(axis=0)
    z = sweep(X * step[:, None])
    xx, zz, xz = (x * x).sum(0), (z * z).sum(0), (x * z).sum(0)
    xe, ze = (x * e).sum(0), (z * e).sum(0)
    det = xx * zz - xz**2
    return e - x * (zz * xe - xz * ze) / det - z * (xx * ze - xz * xe) / det


def _gh_min(Y: np.ndarray, X: np.ndarray, k: int, model: str, step: int = 1) -> tuple[np.ndarray, np.ndarray]:
    """Smallest ADF t over break dates in the middle 70%, and its row, for each column."""
    T = len(Y)
    best, where = np.full(Y.shape[1], np.inf), np.zeros(Y.shape[1], int)
    for at in range(int(np.ceil(TRIM * T)), int(np.floor((1 - TRIM) * T)) + 1, step):
        t = _adf_t(_resid_on_break(Y, X, at, model), k)
        where = np.where(t < best, at, where)
        best = np.minimum(best, t)
    return best, where


def simulate_null(y: np.ndarray, x: np.ndarray, draws: int, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    """Pairs of I(1) series with no cointegration that keep each series' drift and short-run dynamics.

    Differences follow a univariate AR (AIC, at most 12 lags). Residuals are resampled as pairs,
    so shocks may be correlated but levels are not tied together.
    """
    parts = []
    for s in (y, x):
        ds = np.diff(s)
        order = len(ar_select_order(ds, 12, ic="aic", trend="c").ar_lags or [1])
        fit = AutoReg(ds, order, trend="c").fit()
        parts.append((ds.mean(), fit.params[1:], fit.resid - fit.resid.mean()))
    m = min(len(p[2]) for p in parts)
    T, burn = len(y), 100
    pick = rng.integers(0, m, size=(T + burn, draws))
    out = []
    for mean, ar, e in parts:
        shocks = e[-m:][pick]
        ds = lfilter([1.0], np.r_[1.0, -ar], shocks, axis=0)[burn:]
        out.append(np.cumsum(ds + mean, axis=0))
    return out[0], out[1]


def gregory_hansen(y: pd.Series, x: pd.Series, model: str, draws: int = GH_DRAWS, seed: int = SEED, step: int = 1) -> dict:
    """Null: no cointegration. Alternative: cointegration with one shift at an unknown date.

    The ADF lag length is the AIC choice for the residuals without a break and is held fixed.
    """
    Y, X = y.to_numpy()[:, None], x.to_numpy()[:, None]
    Z = np.column_stack([np.ones(len(y)), X] + ([np.arange(len(y))] if model == "C/T" else []))
    k = adfuller(sm.OLS(Y[:, 0], Z).fit().resid, regression="n", autolag="AIC", result_object=False)[2]
    stat, at = _gh_min(Y, X, k, model, step)
    null, _ = _gh_min(*simulate_null(Y[:, 0], X[:, 0], draws, np.random.default_rng(seed)), k, model, step)
    return {"statistic": stat[0], "p": (1 + (null <= stat[0]).sum()) / (draws + 1),
            "crit_5pct": np.quantile(null, 0.05), "best_date": y.index[at[0]].date(), "lags": k, "n": len(y),
            "start": y.index[0].date(), "end": y.index[-1].date()}


# ---------- spurious correlation ----------

def random_walk_correlations(y: np.ndarray, x: np.ndarray, draws: int = RW_DRAWS, seed: int = SEED,
                             drift: bool = True) -> np.ndarray:
    """Level correlations of independent random walks with each series' own drift and resampled own shocks."""
    rng = np.random.default_rng(seed)
    walks = []
    for s in (y, x):
        ds = np.diff(s)
        shocks = (ds - ds.mean())[rng.integers(0, len(ds), size=(len(ds), draws))]
        w = np.vstack([np.zeros(draws), np.cumsum(shocks + (ds.mean() if drift else 0), axis=0)])
        walks.append(w - w.mean(axis=0))
    a, b = walks
    return (a * b).sum(axis=0) / np.sqrt((a**2).sum(axis=0) * (b**2).sum(axis=0))


def spurious(levels: pd.DataFrame, pairs: list[tuple[str, str]], freq: str) -> tuple[pd.DataFrame, dict]:
    rows, sims = [], {}
    for y, x in pairs:
        observed = levels[y].corr(levels[x])
        sim = sims[(y, x)] = random_walk_correlations(levels[y].to_numpy(), levels[x].to_numpy())
        flat = random_walk_correlations(levels[y].to_numpy(), levels[x].to_numpy(), drift=False)
        rows.append({"status": "secondary", "dependent": y, "index": x, "freq": freq, "level_corr": observed,
                     "growth_corr": levels[y].diff().corr(levels[x].diff()),
                     "share_random_walks_at_least": (sim >= observed).mean(), "median_random_walk_corr": np.median(sim),
                     "share_without_drift": (flat >= observed).mean(), "draws": RW_DRAWS, "n": len(levels),
                     "start": levels.index[0].date(), "end": levels.index[-1].date()})
    return pd.DataFrame(rows), sims


# ---------- tables ----------

def eligible(order: pd.DataFrame, y: str, x: str, primary: bool = False) -> bool:
    """The spec's rule: test a pair only if both series look I(1). A primary pair that fails stops the run."""
    failed = [name for name in (y, x) if not order.at[name, "is_i1"]]
    if failed and primary:
        raise ValueError(f"primary pair {y} and {x} cannot be tested: {', '.join(failed)} not I(1)")
    return not failed


def _tests(levels: pd.DataFrame, order: pd.DataFrame, freq: str, ys: list[str]) -> list[dict]:
    """Engle-Granger both ways with and without trend, and Johansen, for each series on each index."""
    rows = []
    for y in ys:
        for x in INDICES:
            real = y.endswith("_real")
            xx = f"{x}_real" if real else x
            if not eligible(order, y, xx, primary=freq == "monthly" and y == "cu"):
                continue
            base = {"dependent": y, "index": xx, "freq": freq, "both_i1": True}
            for trend in ("ct", "c"):
                for a, b, way in ((y, xx, "metal on index"), (xx, y, "index on metal")):
                    r = engle_granger(levels[a], levels[b], trend)
                    if r["p"] < 0.05:
                        r |= error_correction(levels[a], levels[b], trend)
                    rows.append({**base, "test": f"Engle-Granger, {'constant and trend' if trend == 'ct' else 'constant'}",
                                 "direction": way, **r})
            rows.append({**base, "test": "Johansen trace", "direction": "", **johansen(levels[[y, xx]])})
    return rows


def run_tables() -> dict[str, pd.DataFrame]:
    monthly, weekly = monthly_levels(), weekly_levels()
    im, iw = integration(monthly), integration(weekly)
    order = pd.concat({"monthly": im, "weekly": iw}, names=["freq"]).reset_index()
    order.insert(0, "status", "secondary")

    tests = pd.DataFrame(_tests(monthly, im, "monthly", ["cu", "cu_real", "zn", "al"])
                         + _tests(weekly, iw, "weekly", ["cu", "cu_lme", "zn", "al"]))
    is_primary = ((tests.freq == "monthly") & (tests.dependent == "cu") & (tests.direction == "metal on index")
                  & (tests.test == "Engle-Granger, constant and trend"))
    primary = tests[is_primary].assign(family="F4", test=lambda t: "Engle-Granger ct, copper on " + t["index"].map(INDICES))
    primary = primary[["family", "test", "dependent", "index", "freq", "statistic", "p", "crit_5pct", "n", "start", "end", "both_i1"]]
    tests = tests.assign(status=np.where(is_primary, "primary", "secondary"))
    tests = tests[["status", *[c for c in tests if c != "status"]]]

    gh = []
    for freq, levels, orders, ys in (("monthly", monthly, im, ["cu"]), ("weekly", weekly, iw, ["cu", "cu_lme"])):
        for y in ys:
            for x in INDICES:
                if not eligible(orders, y, x):
                    continue
                for model, label in GH_MODELS.items():
                    gh.append({"status": "secondary", "dependent": y, "index": x, "freq": freq, "model": model,
                               "alternative": label, "both_i1": True,
                               **gregory_hansen(levels[y], levels[x], model)})
    gh = pd.DataFrame(gh)
    pairs = [(m, x) for m in ("cu", "zn", "al") for x in INDICES]
    sp_m, sims = spurious(monthly, pairs, "monthly")
    sp_w, _ = spurious(weekly, [("cu", x) for x in INDICES], "weekly")
    sp = pd.concat([sp_m, sp_w], ignore_index=True)
    return {"primary": primary, "integration": order, "cointegration": tests, "gregory_hansen": gh, "spurious": sp,
            "_monthly": monthly, "_sims": sims}


# ---------- chart ----------

def plot(monthly: pd.DataFrame, sims: dict, sp: pd.DataFrame) -> None:
    """Left: shared upward drift. Right: how large level correlations get with no link at all."""
    with mpl.rc_context(STYLE):
        fig = Figure(figsize=(6.6, 2.9), facecolor="white", layout="constrained")
        FigureCanvasAgg(fig)
        ax, h1, h2 = fig.subplots(1, 3, width_ratios=[1.7, 1, 1])
        fig.get_layout_engine().set(w_pad=0.06)
        for a in (ax, h1, h2):
            a.spines[["top", "right"]].set_visible(False)
            a.set_axisbelow(True)
        ax.grid(axis="y", color=GRID, linewidth=0.5)
        for c, colour, label, dy in (("cu", ORANGE, "Copper", -2), ("semi", BLUE, "SOX", 3), ("comp", INK_MUTED, "Nasdaq Comp.", -5)):
            s = 100 * np.exp(monthly[c] - monthly[c].iloc[0])
            ax.plot(s.index, s, color=colour, linewidth=1.3)
            ax.annotate(label, (s.index[-1], s.iloc[-1]), xytext=(3, dy), textcoords="offset points", va="center", fontsize=7)
        ax.set_yscale("log")
        ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}")
        ax.axvline(pd.Timestamp(POST_DATE), color=INK_MUTED, linewidth=0.9, linestyle=(0, (5, 3)))
        ax.annotate("ChatGPT", (pd.Timestamp(POST_DATE), 0.02), xycoords=("data", "axes fraction"), xytext=(-3, 0),
                    textcoords="offset points", ha="right", fontsize=7)
        ax.set_xlim(monthly.index[0], monthly.index[-1] + pd.DateOffset(years=11))
        ax.set_xticks([pd.Timestamp(f"{y}-01-01") for y in (2000, 2010, 2020)], ["2000", "2010", "2020"])
        ax.set_ylabel("Monthly average, May 1994 = 100\n(log scale)")
        ax.set_xlabel("Year")
        ax.set_title("All three trend upwards", fontsize=8, loc="left")
        for a, x in ((h1, "semi"), (h2, "comp")):
            row = sp[(sp.dependent == "cu") & (sp["index"] == x) & (sp.freq == "monthly")].iloc[0]
            a.hist(sims[("cu", x)], bins=np.linspace(-1, 1, 41), weights=np.full(RW_DRAWS, 100 / RW_DRAWS), color="#c9ddf6")
            a.axvline(row.level_corr, color=INK, linewidth=1.2)
            a.set_ylim(0, 30)
            a.annotate(f"Actual {row.level_corr:.2f}\n{100 * row.share_random_walks_at_least:.0f}% of unlinked\npairs at least this",
                       (row.level_corr, 0.99), xycoords=("data", "axes fraction"), xytext=(-4, 0),
                       textcoords="offset points", ha="right", va="top", fontsize=7)
            a.set_title(f"Copper and {'SOX' if x == 'semi' else 'Composite'}", fontsize=8, loc="left")
            a.set_xlabel("Level correlation")
        h1.set_ylabel("Share of simulated unlinked pairs (%)")
        _save(fig, FIGURES, "ext_longrun")


def run() -> dict[str, pd.DataFrame]:
    out = run_tables()
    monthly, sims = out.pop("_monthly"), out.pop("_sims")
    for name, table in out.items():
        table.to_csv(TABLES / f"ext_f4_{name}.csv", index=False)
    plot(monthly, sims, out["spurious"])
    return out
