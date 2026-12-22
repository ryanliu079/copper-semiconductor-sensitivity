"""Descriptive statistics and case-study returns quoted in reports/.

Everything the report quotes that is not already in the regression, robustness
or effect-size tables. Descriptive only: nothing here enters the verdict.
"""
import numpy as np
import pandas as pd
import statsmodels.api as sm

from copper_ai.calendar_align import us_session_for_shfe_day
from copper_ai.model import KEY_TERM, LEVEL

FACTOR = "semi_ret"
SAMPLE_START = "2018-01-01"
POWER_MULTIPLE = 2.8  # 1.96 + 0.84: two-sided 5% test, 80% power

# (event, first SHFE date, last SHFE date). Both ends are included in the return.
SHFE_WINDOWS = [
    ("DeepSeek", "2025-01-27", "2025-01-27"),
    ("DeepSeek and Alphabet", "2025-02-05", "2025-02-05"),
    ("Alphabet", "2025-02-06", "2025-02-06"),
    ("Meta and copper tariff", "2025-07-31", "2025-07-31"),
    ("Meta and copper tariff", "2025-08-01", "2025-08-01"),
    ("AI sell-off", "2026-11-16", "2026-11-20"),
    ("AI sell-off", "2026-11-23", "2026-11-23"),
    ("AI sell-off", "2026-11-24", "2026-11-24"),
    ("AI sell-off", "2026-11-25", "2026-11-25"),
]
# (event, US close the return starts from, last US close). Index only.
US_WINDOWS = [
    ("DeepSeek", "2025-01-24", "2025-01-27"),
    ("Alphabet", "2025-02-04", "2025-02-05"),
    ("AI sell-off", "2026-11-13", "2026-11-20"),
]


def r_squared_split(result, terms: tuple[str, ...] = (FACTOR, KEY_TERM)) -> dict:
    """R-squared of a fitted model, of the same model without `terms`, and the difference."""
    X = result.model.data.orig_exog
    y = result.model.data.orig_endog
    reduced = sm.OLS(y, X.drop(columns=list(terms))).fit()
    return {"full": result.rsquared, "without": reduced.rsquared, "increment": result.rsquared - reduced.rsquared}


def post_sensitivity(result, factor: str = FACTOR) -> dict:
    """beta + gamma with its standard error and interval, from the fit's HAC covariance."""
    test = result.t_test(f"{factor} + {KEY_TERM} = 0")
    lower, upper = np.ravel(test.conf_int(alpha=1 - LEVEL))
    return {"estimate": np.ravel(test.effect)[0], "se": np.ravel(test.sd)[0], "lower": lower, "upper": upper}


def report_stats(
    main, copper, zinc, panel: pd.DataFrame, excluded: pd.DataFrame, daily: pd.DataFrame, rolling: pd.DataFrame
) -> pd.DataFrame:
    """Tidy table indexed by name: value, unit, description.

    `main`, `copper` and `zinc` are fitted results for copper minus zinc, copper
    alone and zinc alone. `daily` is the SHFE daily return table before alignment.
    """
    rows = []

    def add(name, value, unit, description):
        rows.append((name, value, unit, description))

    r2 = r_squared_split(main)
    add("r2_full", float(r2["full"]), "fraction", "R-squared of the main regression")
    add("r2_without_semi", float(r2["without"]), "fraction", f"R-squared without {FACTOR} and {KEY_TERM}, same rows")
    add("r2_increment_semi", float(r2["increment"]), "fraction", "R-squared added by the two semiconductor terms")

    for key, label, fit in [
        ("cu_minus_zn", "copper minus zinc", main),
        ("cu_alone", "copper alone", copper),
        ("zn_alone", "zinc alone (exploratory)", zinc),
    ]:
        add(f"pre_sensitivity_{key}_estimate", float(fit.params[FACTOR]), "pp per 1% semiconductor return",
            f"Pre-period semiconductor sensitivity, {label}: beta")
        for part, value in post_sensitivity(fit).items():
            what = {"estimate": "beta + gamma", "se": "HAC standard error of beta + gamma",
                    "lower": "95% HAC interval, lower", "upper": "95% HAC interval, upper"}[part]
            add(f"post_sensitivity_{key}_{part}", float(value), "pp per 1% semiconductor return",
                f"Post-period semiconductor sensitivity, {label}: {what}")

    post = panel["post"] == 1
    for key, rows_used in [("pre", ~post), ("post", post)]:
        corr = panel.loc[rows_used, FACTOR].corr(panel.loc[rows_used, "spx_ret"])
        add(f"corr_semi_spx_{key}", float(corr), "correlation",
            f"Semiconductor and S&P 500 log returns, panel rows with post = {int(key == 'post')}")

    peak = rolling["coef"].idxmax()
    add("rolling_peak", float(rolling.at[peak, "coef"]), "pp per 1% semiconductor return",
        "Largest rolling 252-observation sensitivity of copper minus zinc")
    add("rolling_peak_date", str(peak.date()), "date", "SHFE date ending the window with the largest rolling sensitivity")

    cu = daily["cu_ret"].loc[SAMPLE_START:]
    add("sd_cu_daily", float(100 * cu.std()), "percent",
        f"Sample SD of cu_ret in shfe_daily_returns.csv: one-session SHFE copper log returns before alignment, "
        f"{cu.index[0].date()} to {cu.index[-1].date()}, {cu.count()} sessions")
    add("sd_cu_panel", float(100 * panel["cu_ret"].std()), "percent",
        f"Sample SD of cu_ret in panel.csv: aligned copper log returns, including two-day intervals, {len(panel)} rows")

    trailing = excluded["reason"].str.startswith("trailing")
    gaps = excluded.loc[~trailing, "reason"]
    add("n_obs", len(panel), "count", "Observations in the main regression")
    add("n_pre", int((~post).sum()), "count", "Observations with post = 0")
    add("n_post", int(post.sum()), "count", "Observations with post = 1")
    add("n_excluded", len(gaps), "count", "Intervals excluded because a value is missing")
    add("n_excluded_usd_only", int(gaps.str.fullmatch(r"usd missing at \w+(; usd missing at \w+)*").sum()), "count",
        "Excluded intervals where the dollar index is the only missing value")
    add("n_trailing", int(trailing.sum()), "count", "SHFE dates after the last common observation, not in the panel")
    add("n_two_day", int((panel["n_shfe_days"] == 2).sum()), "count", "Observations spanning two SHFE sessions")
    add("n_over_two_day", int((panel["n_shfe_days"] > 2).sum()), "count",
        "Observations spanning more than two SHFE sessions")
    add("detectable_change_80pct_power", float(POWER_MULTIPLE * main.bse[KEY_TERM]), "pp per 1% semiconductor return",
        f"{POWER_MULTIPLE} x HAC standard error of gamma: approximate change detectable with 80% power, two-sided 5% test")
    return pd.DataFrame(rows, columns=["name", "value", "unit", "description"]).set_index("name")


def _both(log_return: float) -> tuple[float, float]:
    """(log, simple) return in percent."""
    return 100 * log_return, 100 * np.expm1(log_return)


def case_study_returns(
    daily: pd.DataFrame, semi: pd.Series, shfe_windows=SHFE_WINDOWS, us_windows=US_WINDOWS
) -> pd.DataFrame:
    """Copper, zinc and matching semiconductor returns, in percent, one row per window.

    `daily` holds SHFE log returns; `semi` holds index levels by US date. For an SHFE
    window the index runs from the US session matched to the previous SHFE day
    (`us_base_session`) to the one matched to the last SHFE day (`us_last_session`).
    US windows have no copper or zinc returns.
    """
    semi = semi.dropna().sort_index()
    session = us_session_for_shfe_day(daily.index, semi.index)
    rows = []

    def add(event, basis, first, last, metals, base, end):
        semi_log, semi_simple = _both(np.log(semi[end] / semi[base]))
        rows.append({
            "event": event, "window_basis": basis, "shfe_first": first, "shfe_last": last,
            "shfe_sessions": len(metals),
            **{f"{m}_{kind}_pct": value if len(metals) else np.nan
               for m in ("cu", "zn")
               for kind, value in zip(("log", "simple"), _both(metals[f"{m}_ret"].sum(skipna=False)))},
            "us_base_session": base, "us_last_session": end,
            "us_sessions": int(((semi.index > base) & (semi.index <= end)).sum()),
            "semi_base_level": semi[base], "semi_last_level": semi[end],
            "semi_log_pct": semi_log, "semi_simple_pct": semi_simple,
        })

    for event, first, last in shfe_windows:
        first, last = pd.Timestamp(first), pd.Timestamp(last)
        start, stop = daily.index.get_loc(first), daily.index.get_loc(last)  # KeyError if not a session
        if not 0 < start <= stop:
            raise ValueError(f"window {first.date()} to {last.date()} is reversed or has no previous session")
        add(event, "SHFE", first, last, daily.iloc[start:stop + 1], session.iloc[start - 1], session.iloc[stop])
    for event, base, end in us_windows:
        add(event, "US", pd.NaT, pd.NaT, daily.iloc[:0], pd.Timestamp(base), pd.Timestamp(end))
    return pd.DataFrame(rows)
