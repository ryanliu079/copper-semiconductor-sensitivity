"""US-traded copper test (docs/EXPLORATORY_PLAN.md, E3): CPER against semiconductors on US dates.

Exploratory, not part of the pre-registered specification. Mirrors calendar_align,
with US sessions as the calendar and CSI 300 matched to them.
"""
import numpy as np
import pandas as pd

from copper_ai.calendar_align import _clock, post_dummy
from copper_ai.model import KEY_TERM, PLACEBO_DATES, drop_largest, main_regression, summarise
from copper_ai.panel import SAMPLE_START, _newest, load_csi, load_us_levels
from copper_ai.paths import POST_DATE

LOG_RETURNS = {"cper": "cu_ret", "semi": "semi_ret", "spx": "spx_ret", "usd": "usd_ret", "csi": "csi_ret", "smh": "smh_ret"}
TARIFF_WINDOW = ("2025-02-25", "2025-08-01")  # interval end dates, both included
MAX_ZERO_VOLUME = 0.02


def load_cper() -> pd.DataFrame:
    """Raw Yahoo table, same download date as the other series, indexed by the New York calendar date as printed."""
    df = pd.read_csv(_newest("yahoo_CPER_*.csv"))
    return df.set_index(pd.DatetimeIndex(pd.to_datetime(df["Date"].str[:10]), name="date"))


def data_checks(cper: pd.DataFrame, sessions: pd.DatetimeIndex) -> dict:
    """E3 checks on the raw CPER table over the S&P 500 session range."""
    inside = cper.loc[sessions[0]:sessions[-1]]
    ret = np.log(inside["Adj Close"]).diff()
    return {
        "sessions": len(sessions),
        "session_mismatches": len(inside.index.symmetric_difference(sessions)),
        "duplicates": int(cper.index.duplicated().sum()),
        "missing_closes": int(inside["Adj Close"].isna().sum()),
        "splits": int((inside["Stock Splits"] != 0).sum()),
        **{f"median_volume_{year}": float(group.Volume.median())
           for year, group in inside.groupby(inside.index.year) if year in (2018, 2026)},
        "zero_volume_days": int((inside["Volume"] == 0).sum()),
        "zero_volume_share": (inside["Volume"] == 0).mean(),
        "zero_return_days": int((ret == 0).sum()),
        "moves_over_5pct": int((ret.abs() > 0.05).sum()),
        "largest_move": ret[ret.abs().idxmax()],
        "largest_move_date": ret.abs().idxmax().date(),
    }


def csi_date_for_us_session(us_dates: pd.DatetimeIndex, csi_dates: pd.DatetimeIndex) -> pd.Series:
    """Latest Shanghai date whose 15:00 close is strictly before 16:00 New York on each US date (or NaT)."""
    closes = _clock(csi_dates, 15, "Asia/Shanghai")
    pos = closes.searchsorted(_clock(us_dates, 16, "America/New_York"), side="left") - 1
    # Position -1 (no earlier close) picks up the appended NaT.
    return pd.Series(pd.DatetimeIndex(csi_dates).append(pd.DatetimeIndex([pd.NaT]))[pos], index=us_dates, name="csi_date")


def align_us(us_levels: pd.DataFrame, csi: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (panel, excluded), indexed by the US date ending each interval.

    `us_levels` needs cper, semi, spx, usd, ust10 and smh. The first node only
    anchors the first interval. Sessions after the last node are not returned.
    """
    for name, df in [("us_levels", us_levels), ("csi", csi)]:
        if not (df.index.is_unique and df.index.is_monotonic_increasing):
            raise ValueError(f"{name}: dates must be unique and sorted")
    us = us_levels[us_levels["spx"].notna()]
    if us[["cper", "semi", "smh"]].isna().any(axis=None):
        raise ValueError("CPER, NASDAQSOX or SMH missing on a US session")

    csi_date = csi_date_for_us_session(us.index, csi.index)
    bond_holiday = us["usd"].isna() & us["ust10"].isna()
    nodes, last = [], None
    for t, c in csi_date.items():
        if pd.isna(c) or c == last or bond_holiday[t]:
            continue  # merges into the next node
        nodes.append(t)
        last = c

    levels = us.loc[nodes].assign(csi=csi["csi"].reindex(csi_date[nodes]).to_numpy())
    out = np.log(levels[list(LOG_RETURNS)]).diff().rename(columns=LOG_RETURNS)
    out["d_ust10"] = levels["ust10"].diff()
    out["csi_date"] = csi_date[nodes]
    out["n_us_days"] = pd.Series(us.index.get_indexer(nodes), index=levels.index).diff()
    out["start"] = pd.Series(levels.index, index=levels.index).shift()
    out = out.iloc[1:].astype({"n_us_days": int})

    blank = levels.isna().any(axis=1)
    bad = blank[out.index] | blank[out["start"]].to_numpy()
    return out[~bad], out[bad]


def build_us_panel() -> tuple[pd.DataFrame, pd.DataFrame]:
    us = load_us_levels().assign(cper=load_cper()["Adj Close"])
    panel, excluded = align_us(us, load_csi())
    panel, excluded = panel.loc[SAMPLE_START:], excluded.loc[SAMPLE_START:]
    return panel.assign(post=post_dummy(panel.index, POST_DATE)), excluded


def drop_tariff_window(panel: pd.DataFrame) -> pd.DataFrame:
    first, last = map(pd.Timestamp, TARIFF_WINDOW)
    return panel[(panel.index < first) | (panel.index > last)]


def cper_tests(panel: pd.DataFrame) -> pd.DataFrame:
    """Gamma for the key test, the tariff check and the descriptive variants."""
    pre = panel[panel.index < pd.Timestamp(POST_DATE)]
    tests = {
        "key": (panel, {}),
        "check_no_tariff_window": (drop_tariff_window(panel), {}),
        **{f"descriptive_placebo_{d}": (pre, {"cutoff": d}) for d in PLACEBO_DATES},
        # drop_largest ranks |cu_ret - zn_ret|, so a zero zinc column ranks |CPER|.
        "descriptive_drop_largest_1pct": (drop_largest(panel.assign(zn_ret=0.0)), {}),
        "descriptive_smh_factor": (panel, {"factor": "smh_ret"}),
    }
    rows = {}
    for label, (sample, options) in tests.items():
        row = summarise(main_regression(sample, base=None, **options)).loc[KEY_TERM]
        rows[label] = {**row.to_dict(), "n_dropped": len(panel) - len(sample)}
    out = pd.DataFrame.from_dict(rows, orient="index").rename(columns={"coef": "estimate"})
    out.index.name = "test"
    return out


def reading(lower: float, upper: float) -> str:
    """The E3 reading of the key test."""
    if lower > 0:
        return "sensitivity rose"
    return "fell" if upper < 0 else "no clear change"
