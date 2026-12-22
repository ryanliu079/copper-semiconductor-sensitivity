"""Main regression, rolling sensitivity, robustness checks and verdict (docs/SPEC.md).

Inference: OLS with Newey-West (Bartlett) HAC errors, no small-sample
correction, and normal critical values. These are the large-sample Newey-West
results and the statsmodels HAC defaults. With T near 2,000 the alternative
(T/(T-k) scaling and t critical values) would widen intervals by about 0.4%.
Lags count consecutive panel rows, so excluded intervals are treated as adjacent.
"""
from collections.abc import Iterable, Mapping

import numpy as np
import pandas as pd
import statsmodels.api as sm

from copper_ai.paths import POST_DATE

CONTROLS = ["spx_ret", "csi_ret", "usd_ret", "d_ust10"]
KEY_TERM = "semi_x_post"  # gamma, also when another factor stands in for semi_ret
PLACEBO_DATES = ["2020-01-01", "2021-01-01"]
SECOND_BREAK = "2025-01-01"
SHIFTED_CUTOFF = "2022-12-01"
MEANINGFUL = 0.05  # D-007
COMPARABLE = 0.75  # D-008
LEVEL = 0.95


def nw_lags(T: int) -> int:
    """floor(4 * (T/100)^(2/9)) (D-003)."""
    return int(np.floor(4 * (T / 100) ** (2 / 9)))


def _check(panel: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    """Return the needed columns, refusing anything that would need silent cleaning."""
    missing = [c for c in columns if c not in panel.columns]
    if missing:
        raise KeyError(f"panel lacks columns {missing}")
    if not isinstance(panel.index, pd.DatetimeIndex):
        raise TypeError("panel must have a DatetimeIndex of SHFE dates")
    if not (panel.index.is_monotonic_increasing and panel.index.is_unique):
        raise ValueError("panel dates must be sorted and unique")
    data = panel[columns].astype(float)
    bad = (~np.isfinite(data)).sum()
    if bad.any():
        raise ValueError(f"missing or infinite values: {bad[bad > 0].to_dict()}")
    return data


def _fit(y: pd.Series, X: pd.DataFrame, lags: int | None):
    if len(X) <= X.shape[1]:
        raise ValueError(f"{len(X)} observations for {X.shape[1]} regressors")
    # Scale columns first: the regressors have very different units.
    norms = np.linalg.norm(X, axis=0)
    if (norms == 0).any() or np.linalg.matrix_rank(X / norms) < X.shape[1]:
        raise ValueError("regressors are collinear; coefficients are not identified")
    lags = nw_lags(len(X)) if lags is None else lags
    return sm.OLS(y, X).fit(
        cov_type="HAC",
        cov_kwds={"maxlags": lags, "kernel": "bartlett", "use_correction": False},
        use_t=False,
    )


def _dependent(data: pd.DataFrame, base: str | None) -> pd.Series:
    if base is None:
        return data["cu_ret"].rename("cu_ret")
    return (data["cu_ret"] - data[base]).rename(f"cu_ret - {base}")


def main_regression(
    panel: pd.DataFrame,
    cutoff: str = POST_DATE,
    lags: int | None = None,
    factor: str = "semi_ret",
    base: str | None = "zn_ret",
):
    """Fit the SPEC equation and return the statsmodels result.

    Post is 1 from the first observation on or after `cutoff`. `lags=None`
    applies nw_lags to this sample. `base=None` uses copper alone.
    """
    columns = ["cu_ret", factor, *CONTROLS] + ([base] if base else [])
    data = _check(panel, columns)
    post = (data.index >= pd.Timestamp(cutoff)).astype(float)
    if post.min() == post.max():
        raise ValueError(f"cutoff {cutoff} leaves no observations on one side")

    X = pd.DataFrame({"const": 1.0, factor: data[factor]}, index=data.index)
    X[KEY_TERM] = data[factor] * post
    X["post"] = post
    for c in CONTROLS:
        X[c] = data[c]
    for c in CONTROLS:
        X[f"{c}_x_post"] = data[c] * post
    return _fit(_dependent(data, base), X, lags)


def _sample_info(result) -> dict:
    dates = result.model.data.row_labels
    return {
        "n": int(result.nobs),
        "start": dates[0],
        "end": dates[-1],
        "lags": int(result.cov_kwds["maxlags"]),
    }


def summarise(result) -> pd.DataFrame:
    """One row per term: coef, se, 95% CI, plus N, sample dates and lags."""
    ci = result.conf_int(alpha=1 - LEVEL)
    table = pd.DataFrame(
        {"coef": result.params, "se": result.bse, "lower": ci[0], "upper": ci[1]}
    )
    table.index.name = "term"
    return table.assign(**_sample_info(result))


def rolling_sensitivity(panel: pd.DataFrame, window: int = 252) -> pd.DataFrame:
    """Semiconductor coefficient of copper minus zinc in each `window`-row sample.

    Controls included, no post terms. Dated at the window end, with 95% HAC
    bands using nw_lags(window). Columns: coef, se, lower, upper.
    """
    data = _check(panel, ["cu_ret", "zn_ret", "semi_ret", *CONTROLS])
    if len(data) < window:
        raise ValueError(f"{len(data)} observations is less than the {window} window")
    y = _dependent(data, "zn_ret")
    X = sm.add_constant(data[["semi_ret", *CONTROLS]], has_constant="raise")
    rows = {}
    for end in range(window, len(data) + 1):
        part = slice(end - window, end)
        result = _fit(y.iloc[part], X.iloc[part], None)
        lower, upper = result.conf_int(alpha=1 - LEVEL).loc["semi_ret"]
        rows[data.index[end - 1]] = (result.params["semi_ret"], result.bse["semi_ret"], lower, upper)
    out = pd.DataFrame.from_dict(rows, orient="index", columns=["coef", "se", "lower", "upper"])
    out.index.name = data.index.name
    return out


def drop_largest(panel: pd.DataFrame, share: float = 0.01) -> pd.DataFrame:
    """Drop the ceil(share * T) rows with the largest |cu_ret - zn_ret|."""
    data = _check(panel, ["cu_ret", "zn_ret"])
    size = _dependent(data, "zn_ret").abs().to_numpy()
    # Rounding guards against e.g. 0.01 * 700 = 7.000000000000001.
    n_drop = int(np.ceil(round(share * len(data), 9)))
    keep = np.ones(len(data), dtype=bool)
    keep[np.argsort(-size, kind="stable")[:n_drop]] = False
    return panel.loc[keep]


def robustness(panel: pd.DataFrame) -> pd.DataFrame:
    """The pre-specified checks, one row each: gamma, se, 95% CI, N, dates, lags.

    `n_dropped` counts rows of `panel` not used by that check.
    """
    pre = panel.loc[panel.index < pd.Timestamp(POST_DATE)]
    if "smh_ret" not in panel.columns:
        raise KeyError("panel lacks columns ['smh_ret']")
    smh = panel.loc[panel["smh_ret"].notna()]
    checks = {
        **{f"placebo_{d}": (pre, {"cutoff": d}) for d in PLACEBO_DATES},
        f"break_{SECOND_BREAK}": (panel, {"cutoff": SECOND_BREAK}),
        "aluminium_base": (panel, {"base": "al_ret"}),
        "copper_alone": (panel, {"base": None}),
        "drop_largest_1pct": (drop_largest(panel), {}),
        "smh_factor": (smh, {"factor": "smh_ret"}),
        "five_lags": (panel, {"lags": 5}),
        f"cutoff_{SHIFTED_CUTOFF}": (panel, {"cutoff": SHIFTED_CUTOFF}),
    }
    rows = {}
    for label, (sample, options) in checks.items():
        row = summarise(main_regression(sample, **options)).loc[KEY_TERM]
        rows[label] = {**row.to_dict(), "n_dropped": len(panel) - len(sample)}
    out = pd.DataFrame.from_dict(rows, orient="index").rename(columns={"coef": "estimate"})
    out.index.name = "check"
    return out.astype({"n": int, "lags": int, "n_dropped": int})


def verdict(
    gamma: float,
    lower: float,
    upper: float,
    placebo_estimates: Mapping[str, float] | Iterable[float],
) -> dict:
    """Apply the SPEC interpretation rule to unrounded estimates.

    Returns `verdict` (supports / challenges / leaves open), `interval_vs_0.05`
    (above / below / includes) and `comparable_placebos` (labels, or positions
    if the estimates are unlabelled).
    """
    if isinstance(placebo_estimates, (Mapping, pd.Series)):
        placebos = dict(placebo_estimates.items())
    else:
        placebos = dict(enumerate(placebo_estimates))
    if len(placebos) != len(PLACEBO_DATES):
        raise ValueError(f"expected {len(PLACEBO_DATES)} placebo estimates, got {len(placebos)}")
    if not np.isfinite([gamma, lower, upper, *placebos.values()]).all():
        raise ValueError("estimates must be finite")
    if not lower <= gamma <= upper:
        raise ValueError("gamma must lie inside [lower, upper]")

    comparable = [k for k, v in placebos.items() if gamma > 0 and v >= COMPARABLE * gamma]
    if gamma >= MEANINGFUL and lower > 0 and not comparable:
        outcome = "supports"
    elif upper < MEANINGFUL:
        outcome = "challenges"
    else:
        outcome = "leaves open"

    if lower > MEANINGFUL:
        position = "above"
    elif upper < MEANINGFUL:
        position = "below"
    else:
        position = "includes"
    return {"verdict": outcome, "interval_vs_0.05": position, "comparable_placebos": comparable}
