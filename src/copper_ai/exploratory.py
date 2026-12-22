"""Exploratory tests in docs/EXPLORATORY_PLAN.md: metals basket (E1), unknown break date (E2).

Not part of the pre-registered specification.
"""
import numpy as np
import pandas as pd

from copper_ai.model import CONTROLS, KEY_TERM, main_regression, nw_lags, summarise
from copper_ai.paths import POST_DATE

EXTRA = ("pb", "ni", "sn")
BASKET = ("al", "zn", "pb", "ni", "sn")
NO_ZINC = ("al", "pb", "ni", "sn")
TRIM = 0.15
DRAWS = 999
SEED = 20261222


def add_metals(panel: pd.DataFrame, daily: pd.DataFrame) -> pd.DataFrame:
    """Add daily returns summed over each panel interval: the last n_shfe_days sessions to its date."""
    ends = daily.index.get_indexer(panel.index)
    if (ends < 0).any():
        raise ValueError("panel dates absent from daily returns")
    starts = ends - panel["n_shfe_days"].to_numpy() + 1
    out = panel.copy()
    for col in daily:
        values = daily[col].to_numpy()
        out[col] = [values[a : b + 1].sum() for a, b in zip(starts, ends)]  # NaN propagates
    return out


def _mean(panel: pd.DataFrame, metals) -> pd.Series:
    return panel[[f"{m}_ret" for m in metals]].mean(axis=1, skipna=False)


def dependents(panel: pd.DataFrame) -> dict[str, pd.Series]:
    """Every left-hand side in E1. The first three are the key tests."""
    cu, zn = panel["cu_ret"], panel["zn_ret"]
    out = {
        "cu - basket5": cu - _mean(panel, BASKET),
        "cu - basket4 (no zn)": cu - _mean(panel, NO_ZINC),
        "zn - basket4 (no zn)": zn - _mean(panel, NO_ZINC),
    }
    for m in BASKET:
        if m != "zn":
            out[f"cu - basket without {m}"] = cu - _mean(panel, [x for x in BASKET if x != m])
    for m in ("cu", *BASKET):
        out[f"{m} alone"] = panel[f"{m}_ret"]
    return out


def basket_tests(panel: pd.DataFrame) -> pd.DataFrame:
    rows = {}
    for label, y in dependents(panel).items():
        sample = panel.assign(cu_ret=y)[y.notna()]
        row = summarise(main_regression(sample, base=None)).loc[KEY_TERM]
        rows[label] = {**row.to_dict(), "n_dropped": int(y.isna().sum())}
    out = pd.DataFrame.from_dict(rows, orient="index").rename(columns={"coef": "estimate"})
    out.index.name = "test"
    return out


def _wald(w: np.ndarray, resid: np.ndarray, gamma: np.ndarray, lags: int) -> np.ndarray:
    """Squared t of gamma = w'y with Bartlett HAC variance; one value per column of resid."""
    v = w[:, None] * resid
    var = (v**2).sum(axis=0)
    for lag in range(1, lags + 1):
        var += 2 * (1 - lag / (lags + 1)) * (v[lag:] * v[:-lag]).sum(axis=0)
    return gamma**2 / var


def break_search(panel: pd.DataFrame, y: pd.Series, draws: int = DRAWS, seed: int = SEED) -> tuple[dict, pd.DataFrame]:
    """sup-Wald for a break in the semiconductor coefficient, all other terms free to break too.

    Returns (summary, path); path holds gamma and the Wald statistic at each candidate date.
    """
    T = len(panel)
    Z = np.column_stack([np.ones(T), panel[["semi_ret", *CONTROLS]].to_numpy()])
    y0 = y.to_numpy()
    if not (np.isfinite(Z).all() and np.isfinite(y0).all()):
        raise ValueError("missing or infinite values")
    lags = nw_lags(T)
    # Null model: no break in any coefficient. Column 0 is the data, the rest are bootstrap draws.
    fitted = Z @ np.linalg.lstsq(Z, y0, rcond=None)[0]
    signs = np.random.default_rng(seed).choice([-1.0, 1.0], size=(T, draws))
    Y = np.column_stack([y0, fitted[:, None] + (y0 - fitted)[:, None] * signs])

    best = np.zeros(draws + 1)
    rows = []
    for k in range(int(np.ceil(TRIM * T)), int(np.floor((1 - TRIM) * T)) + 1):
        post = (np.arange(T) >= k).astype(float)
        X = np.column_stack([Z, Z * post[:, None]])
        pinv = np.linalg.pinv(X)
        coef = pinv @ Y
        gamma = coef[Z.shape[1] + 1]  # semi_ret x post
        wald = _wald(pinv[Z.shape[1] + 1], Y - X @ coef, gamma, lags)
        best = np.maximum(best, wald)
        rows.append((panel.index[k], gamma[0], wald[0]))
    path = pd.DataFrame(rows, columns=["date", "gamma", "wald"]).set_index("date")

    top = path["wald"].idxmax()
    launch = panel.index.searchsorted(pd.Timestamp(POST_DATE))
    return {
        "best_date": top,
        "gamma_at_best": path.at[top, "gamma"],
        "sup_wald": path.at[top, "wald"],
        "p_value": (1 + (best[1:] >= best[0]).sum()) / (draws + 1),
        "obs_from_launch": int(panel.index.get_loc(top) - launch),
        "wald_at_launch": path.at[panel.index[launch], "wald"],
        "n": T,
    }, path
