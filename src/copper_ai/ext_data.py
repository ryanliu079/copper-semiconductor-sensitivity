"""Daily, weekly and monthly panels for docs/EXTENSION_SPEC.md.

One rule covers all three: pick endpoint sessions, then measure every series between
consecutive endpoints. Daily endpoints are the nodes of calendar_align, so the daily panel
reproduces data/processed/panel.csv. Weekly and monthly endpoints are the last node of each
ISO week or calendar month at which every main series is present, so periods never overlap.
"""
import functools
from pathlib import Path

import numpy as np
import pandas as pd

from copper_ai import ext_download as ed
from copper_ai import exploratory as ex
from copper_ai.calendar_align import LOG_RETURNS, _nodes, us_session_for_shfe_day
from copper_ai.futures import shfe_returns
from copper_ai.panel import SAMPLE_START, load_contracts, load_csi, load_us_levels
from copper_ai.paths import POST_DATE

FREQS = ("daily", "weekly", "monthly")
BASKET4, BASKET5 = ex.NO_ZINC, ex.BASKET
# US-dated extras: column -> (file stem, value column)
US_EXTRA = {"ndx": ("fred_NASDAQ100", None), "comp": ("fred_NASDAQCOM", None),
            "wti": ("fred_DCOILWTICO", None), "hh": ("fred_DHHNGSP", None),
            **{t.lower(): (f"yahoo_{t}", "Adj Close") for t in ("XLI", "PAVE", "XLB", "IYT", "RSP", "XME")}}
CN_EXTRA = {"infra": "sina_sz399995", "property": "sina_sz399393", "manuf": "sina_sz399233"}


def read(stem: str, value: str | None = None) -> pd.Series:
    """One downloaded series, indexed by the calendar date as printed."""
    path = next(ed.latest().glob(f"{stem}_????-??-??.csv"))
    df = pd.read_csv(path, na_values=".")
    s = pd.Series(df[value or df.columns[1]].to_numpy(), index=pd.to_datetime(df.iloc[:, 0].astype(str).str[:10]))
    return s.sort_index().rename(stem)


def read_monthly_cn(stem: str, value: str) -> pd.Series:
    df = pd.read_csv(next(ed.latest().glob(f"{stem}_????-??-??.csv")))
    month = df.iloc[:, 0].str.extract(r"(\d{4})年(\d{1,2})月")
    return pd.Series(df[value].to_numpy(float), index=pd.to_datetime(month[0] + "-" + month[1] + "-01")).sort_index()


def lme(metal: str) -> pd.DataFrame:
    """LME cash, 3-month (USD/t) and stock (t) by London date."""
    pages = sorted(ed.latest().glob(f"westmetall_{metal}_*.html"))
    out = pd.concat([ed.parse_lme(p.read_text(encoding="utf-8", errors="replace")) for p in pages]).sort_index()
    if out.index.has_duplicates:
        raise ValueError(f"LME {metal}: duplicate dates")
    return out


@functools.cache
def shfe_daily() -> pd.DataFrame:
    """Same-contract daily log returns for the seven metals."""
    main = shfe_returns(load_contracts())
    extra = shfe_returns(load_contracts(ex.EXTRA, "shfe_contracts_extra"), ex.EXTRA)
    return main.join(extra)


def last_before(s: pd.Series, dates: pd.DatetimeIndex, same_day: bool) -> np.ndarray:
    """Latest value of s dated before each date (or on it, if same_day)."""
    s = s.dropna()
    pos = s.index.searchsorted(dates, side="right" if same_day else "left") - 1
    return np.where(pos >= 0, s.to_numpy()[np.maximum(pos, 0)], np.nan)


@functools.cache
def node_levels() -> pd.DataFrame:
    """Every series' level at each common-observation node (rows: SHFE dates)."""
    us = load_us_levels()
    for name, (stem, value) in US_EXTRA.items():
        us[name] = read(stem, value).reindex(us.index)
    us = us[us["spx"].notna()]
    dates = shfe_daily().index[1:]
    session = us_session_for_shfe_day(dates, us.index)
    nodes = _nodes(session, us)
    out = us.loc[session[nodes]].set_axis(nodes)
    out["csi"] = load_csi()["csi"].reindex(nodes)
    for name, stem in CN_EXTRA.items():
        out[name] = read(stem, "close").reindex(nodes)
    out["ttf"] = last_before(read("yahoo_TTFF", "Close"), nodes, same_day=False)
    for m in ("cu", "zn", "al"):
        out[f"lme_{m}"] = last_before(lme(m)["stock"], nodes, same_day=False)
        out[f"shfe_{m}"] = last_before(read(f"shfestock_{m}", "库存"), nodes, same_day=True)
    out["us_session"] = session[nodes]
    return out.rename_axis("date")


def between(levels: pd.DataFrame, daily: pd.DataFrame) -> pd.DataFrame:
    """Changes between consecutive rows of `levels`, with daily futures returns summed over (start, end]."""
    num = levels.drop(columns="us_session")
    logs = np.log(num.drop(columns="ust10").where(num.drop(columns="ust10") > 0)).diff()
    out = logs.rename(columns=lambda c: LOG_RETURNS.get(c, f"{c}_ret"))
    out["d_ust10"] = levels["ust10"].diff()
    out["start"] = pd.Series(levels.index, index=levels.index).shift()
    ends = daily.index.get_indexer(levels.index)
    if (ends < 0).any():
        raise ValueError("endpoint is not an SHFE session")
    cum = daily.to_numpy()
    for j, col in enumerate(daily):
        out[col] = [np.nan] + [cum[a + 1 : b + 1, j].sum() for a, b in zip(ends[:-1], ends[1:])]
    out["n_shfe_days"] = np.r_[0, np.diff(ends)]
    out["us_session"] = levels["us_session"]
    return out.iloc[1:]


def endpoints(levels: pd.DataFrame, freq: str, last_session: pd.Timestamp, weekday: int | None = None) -> pd.DatetimeIndex:
    """Endpoint dates. A final week or month that the sample does not cover to its end is left out."""
    if freq == "daily":
        return levels.index
    full = levels.index[levels[["semi", "spx", "usd", "ust10", "csi"]].notna().all(axis=1)]
    if weekday is None:
        key = full.to_period("W-SUN" if freq == "weekly" else "M")
    else:  # weeks ending on `weekday` (0 = Monday)
        key = full.to_period("W-" + ("MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN")[weekday])
    ends = pd.Series(full, index=key).groupby(level=0).max()
    # Business days left in the final period mean it is incomplete.
    final = ends.index[-1]
    left = pd.bdate_range(last_session + pd.Timedelta(days=1), final.end_time.normalize())
    return pd.DatetimeIndex(ends.iloc[:-1] if len(left) else ends)


def add_dependents(p: pd.DataFrame) -> pd.DataFrame:
    b4 = p[[f"{m}_ret" for m in BASKET4]].mean(axis=1, skipna=False)
    b5 = p[[f"{m}_ret" for m in BASKET5]].mean(axis=1, skipna=False)
    cu, zn = p["cu_ret"], p["zn_ret"]
    return p.assign(**{"cu": cu, "cu - basket4": cu - b4, "cu - zn": cu - zn, "cu - al": cu - p["al_ret"],
                       "cu - basket5": cu - b5, "zn": zn, "zn - basket4": zn - b4, "basket4": b4})


def post(p: pd.DataFrame, cutoff: str = POST_DATE) -> pd.Series:
    """1 when every session after `start`, up to the row date, is on or after cutoff."""
    sessions = shfe_daily().index
    first = sessions[sessions.get_indexer(pd.DatetimeIndex(p["start"])) + 1]
    return pd.Series((first >= pd.Timestamp(cutoff)).astype(float), index=p.index, name="post")


@functools.cache
def yuan_fixings() -> pd.Series:
    """Yuan per US dollar at noon New York time (FRED DEXCHUS), by US date."""
    path = next(ed.latest_fx().glob("fred_DEXCHUS_????-??-??.csv"))
    return pd.read_csv(path, na_values=".", index_col=0, parse_dates=True).iloc[:, 0].dropna().rename("usdcny")


def yuan(p: pd.DataFrame, fixings: pd.Series | None = None) -> pd.Series:
    """Log change in yuan per dollar over each row's window (+ means a weaker yuan).

    Noon in New York is midnight or 1 am in Beijing, so the last fixing before a Shanghai date
    falls inside that date's window, with the same US session as the other US series.
    """
    fx = yuan_fixings() if fixings is None else fixings.dropna()
    end = last_before(fx, pd.DatetimeIndex(p.index), same_day=False)
    begin = last_before(fx, pd.DatetimeIndex(p["start"]), same_day=False)
    return pd.Series(np.log(end / begin), index=p.index, name="yuan")


def lme_window(p: pd.DataFrame, metal: str, prices: pd.Series | None = None) -> pd.Series:
    """LME three-month log change from the fix on each row's start date to the fix on its own date.

    The fix is about five hours after the Shanghai close, so each window covers the same US
    sessions as the row. Blank if either date has no fix (a London holiday).
    """
    px = lme(metal)["three_month"] if prices is None else prices
    end = px.reindex(pd.DatetimeIndex(p.index)).to_numpy(float)
    begin = px.reindex(pd.DatetimeIndex(p["start"])).to_numpy(float)
    return pd.Series(np.log(end / begin), index=p.index, name=f"lme_{metal}")


def next_session(mapped: pd.Series, us: pd.DataFrame) -> pd.DataFrame:
    """Returns over the single US session after each row's mapped session (blank after the last one).

    Not the next panel row: that can span several sessions, or skip some where a row was excluded.
    """
    us = us.loc[us["spx"].notna(), ["semi", "spx"]]
    ahead = np.log(us).diff().shift(-1).loc[pd.DatetimeIndex(mapped)]
    return ahead.set_axis(mapped.index).add_suffix("_next")


def panel(freq: str, weekday: int | None = None) -> pd.DataFrame:
    """The estimation panel. Rows with a main series missing are dropped, as in SPEC."""
    levels = node_levels()
    ends = endpoints(levels, freq, shfe_daily().index[-1], weekday)
    out = between(levels.loc[ends], shfe_daily()).loc[SAMPLE_START:]
    out = out[out[["semi_ret", "spx_ret", "usd_ret", "csi_ret", "d_ust10", "cu_ret", "zn_ret", "al_ret"]].notna().all(axis=1)]
    out = add_dependents(out)
    out["post"] = post(out)
    # What comes after the Shanghai close: the next US session for daily rows, otherwise the next period.
    ahead = (next_session(out["us_session"], load_us_levels()) if freq == "daily"
             else out[["semi_ret", "spx_ret"]].shift(-1).set_axis(["semi_next", "spx_next"], axis=1))
    return out.join(ahead)
