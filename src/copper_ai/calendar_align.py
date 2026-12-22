"""Map US-dated and Shanghai-dated series onto SHFE trading days (SPEC Timing, D-005, D-006).

- SHFE day t takes the latest US session whose 16:00 America/New_York close is
  strictly before 15:00 Asia/Shanghai on t. CSI 300 shares the Shanghai date.
- US sessions are the dates with an S&P 500 value. Dates with only a bond or
  dollar value (e.g. Good Friday) are not sessions; because levels are
  differenced, their change falls into the next session.
- An SHFE date is a common-observation node unless (a) no US session has closed
  since the last node, (b) the dollar and the 10-year yield are both blank on its
  session (bond-market holiday), or (c) no US session maps to it. Non-node days
  merge forward into the next node, for every variable.
- Each interval between nodes s -> t is one observation, indexed by t. Nothing is
  forward-filled: an interval with a missing value is logged as excluded. If just
  one of dollar/yield is blank, t stays a node, so both adjacent intervals go.
"""
import numpy as np
import pandas as pd

LOG_RETURNS = {"csi": "csi_ret", "semi": "semi_ret", "spx": "spx_ret", "usd": "usd_ret", "smh": "smh_ret"}
OPTIONAL = "smh"  # robustness series: a gap here does not exclude an interval


def _clock(dates: pd.DatetimeIndex, hour: int, tz: str) -> pd.DatetimeIndex:
    return (pd.DatetimeIndex(dates) + pd.Timedelta(hours=hour)).tz_localize(tz).tz_convert("UTC")


def us_session_for_shfe_day(shfe_dates: pd.DatetimeIndex, us_dates: pd.DatetimeIndex) -> pd.Series:
    """Latest US session closing strictly before 15:00 Shanghai on each SHFE date (or NaT)."""
    us_dates = pd.DatetimeIndex(us_dates).sort_values()
    closes = _clock(us_dates, 16, "America/New_York")
    pos = closes.searchsorted(_clock(shfe_dates, 15, "Asia/Shanghai"), side="left") - 1
    # Position -1 (no earlier session) picks up the appended NaT.
    return pd.Series(us_dates.append(pd.DatetimeIndex([pd.NaT]))[pos], index=shfe_dates, name="us_session")


def _nodes(session: pd.Series, us: pd.DataFrame) -> pd.DatetimeIndex:
    bond_holiday = us["usd"].isna() & us["ust10"].isna()
    nodes, last = [], None
    for t, s in session.items():
        if pd.isna(s) or s == last or bond_holiday[s]:
            continue
        nodes.append(t)
        last = s
    return pd.DatetimeIndex(nodes)


def align(
    shfe_returns: pd.DataFrame, shanghai_levels: pd.DataFrame, us_levels: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (panel, excluded), both indexed by the SHFE date ending each interval.

    The first node only anchors the first interval, so it has no row of its own.
    SHFE dates after the last node are listed one by one in `excluded`.
    """
    for name, df in [("shfe_returns", shfe_returns), ("shanghai_levels", shanghai_levels), ("us_levels", us_levels)]:
        if not (df.index.is_unique and df.index.is_monotonic_increasing):
            raise ValueError(f"{name}: dates must be unique and sorted")
    dates = shfe_returns.index
    absent = dates.difference(shanghai_levels.index)
    if len(absent):
        raise ValueError(f"SHFE dates absent from shanghai_levels: {list(absent.date)}")
    open_days = shanghai_levels.loc[dates[0]:dates[-1]].index
    lost = open_days.difference(dates)
    if len(lost):
        raise ValueError(f"Shanghai sessions absent from shfe_returns: {list(lost.date)}")
    us = us_levels[us_levels["spx"].notna()]
    if us["semi"].isna().any():
        raise ValueError(f"semi missing on US sessions: {list(us.index[us['semi'].isna()].date)}")

    session = us_session_for_shfe_day(dates, us.index)
    nodes = _nodes(session, us)
    if nodes.empty:
        raise ValueError("no common-observation node")

    # Levels at the nodes, differenced between consecutive nodes.
    levels = us.loc[session[nodes]].set_axis(nodes)
    levels["csi"] = shanghai_levels.loc[nodes, "csi"]
    changes = np.log(levels[list(LOG_RETURNS)]).diff().rename(columns=LOG_RETURNS)
    changes["d_ust10"] = levels["ust10"].diff()

    # Daily SHFE returns summed over (s, t].
    inside = shfe_returns[(dates > nodes[0]) & (dates <= nodes[-1])]
    by_end = inside.groupby(nodes[nodes.searchsorted(inside.index)])
    out = by_end.sum(skipna=False).join(changes)
    out["us_session"] = session[out.index]
    out["n_shfe_days"] = by_end.size()

    # Name the gaps, then split.
    blank = levels.drop(columns=OPTIONAL).isna()
    start = pd.Series(nodes, index=nodes).shift()
    log = []
    for t in out.index:
        reasons = [f"{c} missing at start" for c in blank.columns[blank.loc[start[t]]]]
        reasons += [f"{c} missing at end" for c in blank.columns[blank.loc[t]]]
        reasons += [f"{c} missing within interval" for c in shfe_returns if pd.isna(out.at[t, c])]
        if reasons:
            log.append((t, start[t], session[t], "; ".join(reasons)))
    bad = [row[0] for row in log]
    log += [(t, nodes[-1], session[t], "trailing: no later common observation") for t in dates[dates > nodes[-1]]]
    excluded = pd.DataFrame(log, columns=["date", "start", "us_session", "reason"]).set_index("date")
    excluded.index = pd.DatetimeIndex(excluded.index, name=dates.name)
    return out.drop(index=bad).rename_axis(dates.name), excluded


def post_dummy(dates: pd.DatetimeIndex, cutoff) -> pd.Series:
    """1 from the first date on or after cutoff, else 0."""
    dates = pd.DatetimeIndex(dates)
    return pd.Series((dates >= pd.Timestamp(cutoff)).astype(int), index=dates, name="post")
