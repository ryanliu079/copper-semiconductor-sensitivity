"""Estimation and inference shared by the extension tests (docs/EXTENSION_SPEC.md, Common rules)."""
from collections.abc import Sequence

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

from copper_ai.model import CONTROLS, MEANINGFUL, nw_lags

SEED = 20261224
Z = stats.norm.ppf(0.975)


def design(p: pd.DataFrame, factors: Sequence[str], controls: Sequence[str] = tuple(CONTROLS),
           post: pd.Series | None = None, interact: Sequence[str] | None = None) -> pd.DataFrame:
    """const, post, every regressor, and each interacted one as `<name>_x_post` (all of them by default)."""
    post = p["post"] if post is None else post
    names = [*factors, *controls]
    X = pd.DataFrame({"const": 1.0, "post": post}, index=p.index)
    for c in names:
        X[c] = p[c]
    for c in names if interact is None else interact:
        X[f"{c}_x_post"] = p[c] * post
    return X


def fit(y: pd.Series, X: pd.DataFrame, small: bool = False, lags: int | None = None):
    """OLS with Bartlett HAC errors. small=True scales the variance by T/(T-k) and uses t(T-k)."""
    if not (np.isfinite(X.to_numpy(float)).all() and np.isfinite(y.to_numpy(float)).all()):
        raise ValueError("missing or infinite values")
    norms = np.linalg.norm(X, axis=0)
    if len(X) <= X.shape[1] or (norms == 0).any() or np.linalg.matrix_rank(X / norms) < X.shape[1]:
        raise ValueError("coefficients are not identified")
    return sm.OLS(y, X).fit(cov_type="HAC", use_t=small, cov_kwds={
        "maxlags": nw_lags(len(X)) if lags is None else lags, "kernel": "bartlett", "use_correction": small})


def contrast(res, weights: dict[str, float]) -> dict:
    """Estimate, SE, 95% interval, p, minimum detectable change and power for a sum of coefficients."""
    names = list(res.params.index)
    r = np.zeros(len(names))
    for k, w in weights.items():
        r[names.index(k)] = w
    est = float(r @ res.params.to_numpy())
    se = float(np.sqrt(r @ np.asarray(res.cov_params()) @ r))
    dist = stats.t(res.df_resid) if res.use_t else stats.norm
    crit = dist.ppf(0.975)
    return {"estimate": est, "se": se, "lower": est - crit * se, "upper": est + crit * se,
            "p": float(2 * dist.sf(abs(est / se))), "n": int(res.nobs), "k": len(names),
            "lags": int(res.cov_kwds["maxlags"]), "mde80": 2.8 * se,
            "power_0.05": power(0.05, se, crit), "power_0.10": power(0.10, se, crit),
            "start": res.model.data.row_labels[0].date(), "end": res.model.data.row_labels[-1].date()}


def power(true: float, se: float, crit: float = Z) -> float:
    """Approximate chance of a two-sided 5% rejection if the true change is `true`."""
    return float(stats.norm.sf(crit - true / se) + stats.norm.cdf(-crit - true / se))


def wald(res, names: Sequence[str]) -> dict:
    """Joint test that the named coefficients are all zero: chi-squared, or F when res uses t."""
    idx = [list(res.params.index).index(n) for n in names]
    b, V = res.params.to_numpy()[idx], np.asarray(res.cov_params())[np.ix_(idx, idx)]
    w, q = float(b @ np.linalg.solve(V, b)), len(idx)
    p = stats.f.sf(w / q, q, res.df_resid) if res.use_t else stats.chi2.sf(w, q)
    return {"wald": w, "df": q, "p": float(p)}


def wild_p(y: pd.Series, X: pd.DataFrame, weights: dict[str, float], draws: int = 9999, seed: int = SEED,
           lags: int | None = None) -> float:
    """Wild bootstrap-t p-value for a contrast = 0, null imposed, Rademacher weights, HAC studentised."""
    Xn, yn = X.to_numpy(float), y.to_numpy(float)
    scale = np.linalg.norm(Xn, axis=0)
    Xn = Xn / scale
    r = np.array([weights.get(c, 0.0) for c in X.columns]) / scale
    lags = nw_lags(len(yn)) if lags is None else lags
    inv = np.linalg.inv(Xn.T @ Xn)
    pinv = inv @ Xn.T
    b = pinv @ yn
    b0 = b - inv @ r * (r @ b) / (r @ inv @ r)  # least squares subject to r'b = 0
    e0 = yn - Xn @ b0
    signs = np.random.default_rng(seed).choice([-1.0, 1.0], size=(len(yn), draws))
    Y = np.column_stack([yn, (Xn @ b0)[:, None] + e0[:, None] * signs])
    B = pinv @ Y
    v = (r @ pinv)[:, None] * (Y - Xn @ B)
    var = (v**2).sum(axis=0)
    for lag in range(1, lags + 1):
        var += 2 * (1 - lag / (lags + 1)) * (v[lag:] * v[:-lag]).sum(axis=0)
    t = np.abs(r @ B) / np.sqrt(var)
    return float((1 + (t[1:] >= t[0]).sum()) / (draws + 1))


def holm(p: Sequence[float]) -> np.ndarray:
    p = np.asarray(p, float)
    order = np.argsort(p)
    out = np.empty(len(p))
    out[order] = np.minimum(1, np.maximum.accumulate((len(p) - np.arange(len(p))) * p[order]))
    return out


def bh(p: Sequence[float]) -> np.ndarray:
    p = np.asarray(p, float)
    order = np.argsort(p)[::-1]
    out = np.empty(len(p))
    out[order] = np.minimum(1, np.minimum.accumulate(len(p) / (len(p) - np.arange(len(p))) * p[order]))
    return out


def reading(estimate: float, upper: float, p_holm: float) -> str:
    """The spec's reading of a change in sensitivity."""
    if estimate >= MEANINGFUL and p_holm < 0.05:
        return "rise"
    return "meaningful rise challenged" if upper < MEANINGFUL else "left open"
