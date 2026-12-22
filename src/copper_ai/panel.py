"""Assemble the aligned analysis panel in data/processed/."""
from pathlib import Path

import pandas as pd

from copper_ai import clean, snapshot
from copper_ai.calendar_align import align, post_dummy
from copper_ai.futures import shfe_returns
from copper_ai.paths import DATA_INTERIM, DATA_PROCESSED, DATA_RAW, POST_DATE

SAMPLE_START = "2018-01-01"
FRED = {"semi": "NASDAQSOX", "spx": "SP500", "usd": "DTWEXBGS", "ust10": "DGS10"}


def _newest(pattern: str) -> Path:
    files = sorted(snapshot.latest(DATA_RAW).glob(pattern))
    if not files:
        raise FileNotFoundError(f"no raw file matches {pattern}; run with --download")
    return files[-1]


def load_contracts(products: tuple[str, ...] = clean.PRODUCTS, name: str = "shfe_contracts") -> pd.DataFrame:
    """SHFE contract table, cached because parsing the workbooks takes about 50 s."""
    raw = snapshot.latest(DATA_RAW)
    cache = DATA_INTERIM / f"{name if raw == DATA_RAW else f'{raw.name}_{name}'}.csv.gz"
    inputs = [*raw.glob("shfe_*"), Path(clean.__file__)]
    if cache.exists() and cache.stat().st_mtime > max(p.stat().st_mtime for p in inputs):
        return pd.read_csv(cache, parse_dates=["date"])
    df = clean.load_shfe(raw, products)
    df.to_csv(cache, index=False)
    return df


def check_us_levels(us: pd.DataFrame) -> pd.DataFrame:
    """Raise on gaps that alignment would otherwise mistake for a market holiday."""
    if not us["spx"].notna().equals(us["semi"].notna()):
        raise ValueError("SP500 and NASDAQSOX have different sessions")
    spx = us["spx"].dropna().index
    smh = us["smh"].dropna().loc[spx[0]:spx[-1]].index
    if not spx.equals(smh):
        raise ValueError(f"SP500 and SMH sessions differ: {list(spx.symmetric_difference(smh).date)}")
    d = us.index[us["spx"].notna() & us["usd"].isna() & us["ust10"].isna()]
    # Blanks after the last dollar or yield value are publication lag; align() trims that tail.
    d = d[d <= us[["usd", "ust10"]].dropna(how="all").index.max()]
    columbus = (d.month == 10) & (d.day_of_week == 0) & (d.day >= 8) & (d.day <= 14)
    # Veterans Day is 11 November, observed on Monday the 12th when the 11th is a Sunday.
    # The bond market does not close on the Friday when the 11th is a Saturday.
    veterans = (d.month == 11) & ((d.day == 11) | ((d.day == 12) & (d.day_of_week == 0)))
    if not (columbus | veterans).all():
        raise ValueError(f"dollar and yield both blank on ordinary days: {list(d[~(columbus | veterans)].date)}")
    return us


def load_us_levels() -> pd.DataFrame:
    cols = {
        name: pd.read_csv(_newest(f"fred_{code}_*.csv"), index_col=0, parse_dates=True, na_values=".").iloc[:, 0]
        for name, code in FRED.items()
    }
    smh = pd.read_csv(_newest("yahoo_SMH_*.csv"))
    # Dates carry a New York offset; keep the calendar date as printed.
    cols["smh"] = pd.Series(smh["Adj Close"].to_numpy(), index=pd.to_datetime(smh["Date"].str[:10]))
    return check_us_levels(pd.DataFrame(cols).sort_index())


def load_csi() -> pd.DataFrame:
    df = pd.read_csv(_newest("sina_sh000300_*.csv"), parse_dates=["date"], index_col="date")
    return df[["close"]].rename(columns={"close": "csi"})


def build_panel() -> pd.DataFrame:
    """Columns: cu_ret, zn_ret, al_ret, au_ret, semi_ret, smh_ret, spx_ret, csi_ret,
    usd_ret, d_ust10, us_session, n_shfe_days, post. Indexed by SHFE trading date."""
    daily = shfe_returns(load_contracts())
    daily.to_csv(DATA_PROCESSED / "shfe_daily_returns.csv")
    panel, excluded = align(daily.iloc[1:], load_csi(), load_us_levels())  # first day has no return
    panel, excluded = panel.loc[SAMPLE_START:], excluded.loc[SAMPLE_START:]
    panel = panel.assign(post=post_dummy(panel.index, POST_DATE))
    panel.to_csv(DATA_PROCESSED / "panel.csv")
    excluded.to_csv(DATA_PROCESSED / "excluded_intervals.csv")
    return panel
