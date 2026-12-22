"""End-to-end panel test on small fixture files, and source-gap checks."""
import numpy as np
import pandas as pd
import pytest

from copper_ai import panel as pn

US = pd.bdate_range("2017-12-26", "2018-01-10").drop(pd.Timestamp("2018-01-01"))
CN = pd.bdate_range("2017-12-27", "2018-01-10").drop(pd.Timestamp("2018-01-01"))
LEVELS = {"NASDAQSOX": 1000.0, "SP500": 2000.0, "DTWEXBGS": 100.0, "DGS10": 2.0}


def _level(code, i):
    step = {"NASDAQSOX": 7.0, "SP500": 3.0, "DTWEXBGS": 0.1, "DGS10": 0.01}[code]
    return LEVELS[code] + step * i


@pytest.fixture
def raw(tmp_path, monkeypatch):
    for code in LEVELS:
        pd.DataFrame({"observation_date": US, code: [_level(code, i) for i in range(len(US))]}).to_csv(
            tmp_path / f"fred_{code}_2018-01-11.csv", index=False)
    pd.DataFrame({"Date": [f"{d.date()} 00:00:00-05:00" for d in US], "Close": 50.0,
                  "Adj Close": [40.0 + i for i in range(len(US))]}).to_csv(
        tmp_path / "yahoo_SMH_2018-01-11.csv", index=False)
    pd.DataFrame({"date": CN, "open": 1.0, "close": [4000.0 + 5 * i for i in range(len(CN))]}).to_csv(
        tmp_path / "sina_sh000300_2018-01-11.csv", index=False)
    contracts = pd.DataFrame([
        {"contract": f"{p}1803", "date": d, "close": base + i, "settle": 9.0, "volume": 1, "open_interest": 5}
        for p, base in [("cu", 500.0), ("zn", 300.0), ("al", 200.0), ("au", 100.0)] for i, d in enumerate(CN)])
    monkeypatch.setattr(pn, "DATA_RAW", tmp_path)
    monkeypatch.setattr(pn.clean, "vintage", lambda raw: "2018-01-11")
    monkeypatch.setattr(pn, "DATA_PROCESSED", tmp_path)
    monkeypatch.setattr(pn, "load_contracts", lambda: contracts)
    return tmp_path


def test_each_column_comes_from_its_own_source(raw):
    p = pn.build_panel()
    assert p.index[0] == pd.Timestamp("2018-01-02")  # sample start
    t = pd.Timestamp("2018-01-05")  # SHFE Friday: US sessions 3 Jan -> 4 Jan
    i, j = US.get_loc("2018-01-04"), CN.get_loc(t)
    row = p.loc[t]
    assert row["us_session"] == pd.Timestamp("2018-01-04")
    for col, code in [("semi_ret", "NASDAQSOX"), ("spx_ret", "SP500"), ("usd_ret", "DTWEXBGS")]:
        assert row[col] == pytest.approx(np.log(_level(code, i) / _level(code, i - 1)))
    assert row["d_ust10"] == pytest.approx(0.01)
    assert row["smh_ret"] == pytest.approx(np.log((40 + i) / (39 + i)))  # adjusted close
    assert row["csi_ret"] == pytest.approx(np.log((4000 + 5 * j) / (3995 + 5 * j)))
    assert row["cu_ret"] == pytest.approx(np.log((500 + j) / (499 + j)))
    assert row["zn_ret"] == pytest.approx(np.log((300 + j) / (299 + j)))


def test_lost_shfe_session_raises(raw, monkeypatch):
    full = pn.load_contracts()
    monkeypatch.setattr(pn, "load_contracts", lambda: full[full["date"] != "2018-01-04"])
    with pytest.raises(ValueError, match="absent from shfe_returns"):
        pn.build_panel()


@pytest.mark.parametrize("cols", [["spx"], ["spx", "semi", "usd", "ust10"], ["usd", "ust10"]])
def test_unexpected_us_gap_raises(raw, cols):
    us = pn.load_us_levels()
    us.loc["2018-01-04", cols] = np.nan
    with pytest.raises(ValueError):
        pn.check_us_levels(us)


def test_bond_holidays_are_allowed(raw):
    us = pd.DataFrame(1.0, index=pd.bdate_range("2018-10-01", "2018-11-30"), columns=["spx", "semi", "smh", "usd", "ust10"])
    us.loc[["2018-10-08", "2018-11-12"], ["usd", "ust10"]] = np.nan
    pn.check_us_levels(us)


@pytest.mark.parametrize("day, allowed", [
    ("2025-11-11", True),   # Tuesday
    ("2018-11-12", True),   # Monday after a Sunday 11th
    ("2026-11-12", False),  # Thursday
    ("2026-11-10", False),  # Tuesday
    ("2023-11-10", False),  # Friday before a Saturday 11th: the bond market was open
    ("2024-10-14", True),   # Columbus Day
    ("2024-10-15", False),
])
def test_only_real_bond_holidays_pass(day, allowed):
    us = pd.DataFrame(1.0, index=pd.bdate_range(end=pd.Timestamp(day) + pd.offsets.BDay(2), periods=5), columns=["spx", "semi", "smh", "usd", "ust10"])
    us.loc[day, ["usd", "ust10"]] = np.nan
    if allowed:
        pn.check_us_levels(us)
    else:
        with pytest.raises(ValueError):
            pn.check_us_levels(us)


def test_publication_lag_at_the_end_is_not_a_gap():
    us = pd.DataFrame(1.0, index=pd.bdate_range("2026-12-14", periods=5), columns=["spx", "semi", "smh", "usd", "ust10"])
    us.loc["2026-12-16":, "usd"] = np.nan
    us.loc["2026-12-17":, "ust10"] = np.nan
    pn.check_us_levels(us)
    us.loc["2026-12-15", ["usd", "ust10"]] = np.nan  # a real gap in the middle still fails
    with pytest.raises(ValueError):
        pn.check_us_levels(us)
