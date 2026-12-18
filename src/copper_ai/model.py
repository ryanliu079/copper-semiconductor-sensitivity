"""Main regression and robustness checks (docs/SPEC.md).

Do not run on real data until docs/SPEC.md is marked FROZEN.
"""
import pandas as pd


def main_regression(panel: pd.DataFrame, nw_lags: int):
    """OLS of (cu_ret - zn_ret) on A, A x Post, Post, controls and controls x Post,
    with HAC (Newey-West) errors. Returns the fitted statsmodels result."""
    raise NotImplementedError


def rolling_sensitivity(panel: pd.DataFrame, window: int = 252) -> pd.Series:
    raise NotImplementedError


def placebo_breaks(panel: pd.DataFrame, dates: list[str], nw_lags: int) -> pd.DataFrame:
    raise NotImplementedError
