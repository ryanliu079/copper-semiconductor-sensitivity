"""Exchange-clock alignment for the frozen 24 December timing study."""

import hashlib
import numpy as np
import pandas as pd

from copper_ai.paths import DATA_RAW as RAW, POST_DATE
from copper_ai.futures import select_contracts
from copper_ai.panel import load_contracts

NY = "America/New_York"
SH = "Asia/Shanghai"
VINTAGE = "2026-12-24"


def checked(name):
    path = RAW / f"{name}_{VINTAGE}"
    path = path.with_suffix(".csv" if name.startswith("hexas") else ".parquet")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if not any(
        path.name in s and digest in s
        for s in (RAW / "MANIFEST.md").read_text().splitlines()
    ):
        raise ValueError(f"Unverified data: {path}")
    return path


def ends(starts, minutes):
    return (starts + pd.Timedelta(minutes=minutes)).tz_convert(NY).tz_localize(None)


def prices(frame):
    if not frame.index.is_unique:
        raise ValueError("duplicate timestamp")
    return frame.close.where((frame.close > 0) & (frame.volume > 0))


def us(symbol):
    bars = pd.read_parquet(checked("syncster_" + symbol)).set_index("ts").sort_index()
    if not bars.symbol.eq(symbol).all():
        raise ValueError(symbol)
    bars.index = ends(bars.index, 1)
    return prices(bars.loc["2018":"2025-06"].between_time("09:31", "16:00"))


def etf_checks(symbol, series):
    yahoo = pd.read_csv(RAW / f"yahoo_{symbol}_2026-12-22.csv")
    yahoo.index = pd.to_datetime(yahoo.Date.str[:10])
    closes = series.dropna().groupby(series.dropna().index.normalize()).last()
    ratio = (closes / yahoo.Close.reindex(closes.index)).dropna()
    return dict(
        asset=symbol,
        n=len(ratio),
        median_ratio=ratio.median(),
        outside_10bp=int(((ratio / ratio.median() - 1).abs() > 0.001).sum()),
        max_abs_bp=(ratio / ratio.median() - 1).abs().max() * 1e4,
    )


def copper():
    all_contracts = load_contracts()
    cu = all_contracts[all_contracts.contract.str.startswith("cu")]
    leaders = select_contracts(cu)
    sessions = leaders.to_frame()
    sessions["evening"] = sessions.index.to_series().shift()
    sessions = sessions.loc["2018":"2025-06"].copy()
    sessions["volume"] = (
        cu.set_index(["date", "contract"])
        .volume.reindex(pd.MultiIndex.from_arrays([sessions.index, sessions.contract]))
        .values
    )
    segments = []
    for contract, group in sessions.groupby("contract"):
        bars = pd.read_csv(
            checked("hexas_" + contract.upper()), index_col="datetime", parse_dates=True
        ).sort_index()
        close = prices(bars)
        official = cu[cu.contract == contract].set_index("date").close.loc[group.index]
        latest = bars.close.reindex(group.index + pd.Timedelta("14:55:00")).set_axis(
            group.index
        )
        sessions.loc[group.index, "official"] = official
        sessions.loc[group.index, "archive"] = latest
        start = close.reindex(group.index + pd.Timedelta("09:00:00")).values
        finish = close.reindex(group.index + pd.Timedelta("14:55:00")).values
        sessions.loc[group.index, "day_ret"] = np.log(finish / start)
        # Use the date of the evening open, even after midnight and on Friday nights.
        evening = (bars.index - pd.Timedelta(hours=2)).normalize()
        take = evening.isin(group.evening) & (
            (bars.index.hour >= 21) | (bars.index.hour < 1)
        )
        night_volume = (
            bars.volume[take]
            .groupby(evening[take])
            .sum()
            .reindex(group.evening, fill_value=0)
        )
        days = bars.between_time("09:00", "14:55")
        day_volume = (
            days.volume.groupby(days.index.normalize()).sum().reindex(group.index)
        )
        sessions.loc[group.index, "bar_volume"] = day_volume + night_volume.values
        seg = close[take].to_frame("cu")
        seg["date"] = group.index[
            pd.DatetimeIndex(group.evening).get_indexer(evening[take])
        ]
        seg["contract"] = contract
        seg.index = ends(seg.index.tz_localize(SH), 5)
        segments.append(seg)
    out = pd.concat(segments).sort_index()
    if not out.index.is_unique:
        raise ValueError("more than one copper contract per timestamp")
    return out, sessions


def panel(cu, semi, spy):
    grid = cu.join(semi.rename("semi")).join(spy.rename("spy"))
    out = grid.between_time("09:40", "11:30")[["date", "contract"]].copy()
    for offset in (-5, 0, 5, 15, 30):
        at = grid.reindex(out.index + pd.Timedelta(minutes=offset)).set_axis(out.index)
        valid = at.contract.eq(out.contract) & at.date.eq(out.date)
        for name in ["cu", "semi", "spy"] if offset <= 0 else ["cu", "semi"]:
            x = np.log(at[name].where(valid))
            if offset == -5:
                out[name] = -x
            elif offset == 0:
                out[name] += x
            else:
                out[name + str(offset)] = x - np.log(grid.loc[out.index, name])
    out["post"] = (out.date >= POST_DATE).astype(int)
    return out.dropna().rename_axis("t")


def build():
    cu, sessions = copper()
    spy = us("SPY")
    panels, checks = {}, []
    for s in ("SMH", "SOXX"):
        semi = us(s)
        checks.append(etf_checks(s, semi))
        panels[s] = panel(cu, semi, spy)
    sessions["night_bars"] = (
        cu.groupby("date").cu.count().reindex(sessions.index, fill_value=0)
    )
    for s, p in panels.items():
        sessions[s] = p.groupby("date").size().reindex(sessions.index, fill_value=0)
    return panels, sessions, pd.DataFrame(checks)


def clock_panel(sessions):
    keep = (
        (sessions.index.day_of_week >= 1)
        & (sessions.index.day_of_week <= 4)
        & ((sessions.index - sessions.evening) == pd.Timedelta(days=1))
    )
    frame = sessions.loc[keep, ["day_ret"]].rename(columns={"day_ret": "cu"})
    for symbol, key in [("SMH", "semi"), ("SPY", "spy")]:
        series = us(symbol)

        def at(time, prior=False):
            stamps = frame.index + pd.Timedelta(time) - pd.Timedelta(days=int(prior))
            return np.log(series.reindex(stamps).values)

        frame[key + "_late"] = at("16:00:00", True) - at("13:05:00", True)
        frame[key + "_gap"] = at("09:35:00") - at("16:00:00", True)
        frame[key + "_remaining"] = at("16:00:00") - at("09:35:00")
        frame[key + "_full"] = frame[key + "_gap"] + frame[key + "_remaining"]
    return frame.dropna()
