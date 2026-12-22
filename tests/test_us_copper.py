"""US-dated calendar and E3 samples, on synthetic data with hand-computed values."""
import numpy as np
import pandas as pd
import pytest

from copper_ai import us_copper as uc

D = pd.Timestamp


def _csi(dates, start=100.0):
    return pd.DataFrame({"csi": start * np.exp(0.01 * np.arange(len(dates)))}, index=pd.DatetimeIndex(dates))


def _us(dates):
    """Per-session changes: cper 0.02, semi 0.03, spx 0.005, usd 0.001, smh 0.04 (logs), yield 0.01."""
    i = np.arange(len(dates))
    steps = {"cper": 0.02, "semi": 0.03, "spx": 0.005, "usd": 0.001, "smh": 0.04}
    us = pd.DataFrame({k: 50 * np.exp(v * i) for k, v in steps.items()}, index=pd.DatetimeIndex(dates))
    return us.assign(ust10=2 + 0.01 * i)


@pytest.mark.parametrize("day, utc_close", [
    ("2024-03-08", "2024-03-08 21:00"), ("2024-03-11", "2024-03-11 20:00"),  # clocks forward 10 March
    ("2024-11-01", "2024-11-01 20:00"), ("2024-11-04", "2024-11-04 21:00"),  # clocks back 3 November
])
def test_same_date_csi_across_dst(day, utc_close):
    assert uc._clock(pd.DatetimeIndex([day]), 16, "America/New_York")[0] == D(utc_close, tz="UTC")
    csi_dates = pd.bdate_range("2024-03-01", "2024-11-08")
    assert uc.csi_date_for_us_session(pd.DatetimeIndex([day]), csi_dates).iloc[0] == D(day)


def test_csi_match_never_uses_a_later_close_and_can_be_missing():
    got = uc.csi_date_for_us_session(pd.DatetimeIndex(["2024-01-02", "2024-01-04"]),
                                     pd.DatetimeIndex(["2024-01-03", "2024-01-05"]))
    assert pd.isna(got.iloc[0]) and got.iloc[1] == D("2024-01-03")


def test_golden_week_merges_forward():
    # Shanghai shut 2-6 October 2023; US open all week. 29 September to 9 October is six sessions.
    # 9 October is left as an ordinary day here (the bond holiday has its own test).
    us = _us(pd.bdate_range("2023-09-28", "2023-10-10"))
    csi = _csi(pd.bdate_range("2023-09-28", "2023-10-10").drop(pd.bdate_range("2023-10-02", "2023-10-06")))
    panel, excluded = uc.align_us(us, csi)
    assert list(panel.index) == [D("2023-09-29"), D("2023-10-09"), D("2023-10-10")]
    row = panel.loc["2023-10-09"]
    assert row["n_us_days"] == 6 and row["start"] == D("2023-09-29")
    assert row["cu_ret"] == pytest.approx(0.12) and row["semi_ret"] == pytest.approx(0.18)
    assert row["d_ust10"] == pytest.approx(0.06) and row["csi_ret"] == pytest.approx(0.01)
    assert excluded.empty


def test_us_only_closure_compounds_csi():
    # US shut on 4 July 2024 (Thursday), Shanghai open.
    us = _us(pd.bdate_range("2024-07-02", "2024-07-08").drop(D("2024-07-04")))
    panel, _ = uc.align_us(us, _csi(pd.bdate_range("2024-07-02", "2024-07-08")))
    row = panel.loc["2024-07-05"]
    assert row["csi_ret"] == pytest.approx(0.02) and row["cu_ret"] == pytest.approx(0.02)
    assert row["n_us_days"] == 1


def test_date_with_only_bond_values_is_not_a_session():
    # Good Friday, 29 March 2024: yield published, stocks shut.
    us = _us(pd.bdate_range("2024-03-27", "2024-04-02"))
    us.loc["2024-03-29", ["cper", "semi", "spx", "smh"]] = np.nan
    panel, _ = uc.align_us(us, _csi(pd.bdate_range("2024-03-27", "2024-04-02")))
    assert D("2024-03-29") not in panel.index
    assert panel.at[D("2024-04-01"), "d_ust10"] == pytest.approx(0.02)
    assert panel.at[D("2024-04-01"), "csi_ret"] == pytest.approx(0.02)


def test_bond_holiday_merges_forward():
    # Columbus Day, 14 October 2024: stocks open, dollar and yield both blank.
    dates = pd.bdate_range("2024-10-10", "2024-10-16")
    us = _us(dates)
    us.loc["2024-10-14", ["usd", "ust10"]] = np.nan
    panel, excluded = uc.align_us(us, _csi(dates))
    assert D("2024-10-14") not in panel.index and excluded.empty
    row = panel.loc["2024-10-15"]
    assert row["n_us_days"] == 2
    assert [row[c] for c in ("cu_ret", "csi_ret", "usd_ret", "d_ust10")] == pytest.approx([0.04, 0.02, 0.002, 0.02])


def test_dollar_only_gap_excludes_both_neighbours():
    dates = pd.bdate_range("2024-06-03", "2024-06-07")
    us = _us(dates)
    us.loc["2024-06-05", "usd"] = np.nan
    panel, excluded = uc.align_us(us, _csi(dates))
    assert list(excluded.index) == [D("2024-06-05"), D("2024-06-06")]
    assert list(panel.index) == [D("2024-06-04"), D("2024-06-07")]


def test_cumulative_returns_are_conserved():
    dates = pd.bdate_range("2023-09-20", "2023-10-20")
    us = _us(dates)
    us.loc["2023-10-09", ["usd", "ust10"]] = np.nan
    us.loc["2023-10-17", "usd"] = np.nan
    csi = _csi(dates.drop(pd.bdate_range("2023-10-02", "2023-10-06")))
    panel, excluded = uc.align_us(us, csi)
    total = pd.concat([panel, excluded])
    # 22 steps from 20 September to 20 October; CSI has five fewer sessions, so 17 steps.
    assert len(excluded) == 2
    assert total["n_us_days"].sum() == 22
    assert total["cu_ret"].sum() == pytest.approx(22 * 0.02)
    assert total["semi_ret"].sum() == pytest.approx(22 * 0.03)
    assert total["csi_ret"].sum() == pytest.approx(17 * 0.01)
    assert total["d_ust10"].sum() == pytest.approx(22 * 0.01)


def test_missing_cper_on_a_session_is_refused():
    dates = pd.bdate_range("2024-06-03", "2024-06-07")
    us = _us(dates)
    us.loc["2024-06-05", "cper"] = np.nan
    with pytest.raises(ValueError, match="CPER"):
        uc.align_us(us, _csi(dates))


def test_tariff_window_includes_both_ends():
    panel = pd.DataFrame({"x": 1}, index=pd.DatetimeIndex(["2025-02-24", "2025-02-25", "2025-08-01", "2025-08-04"]))
    assert list(uc.drop_tariff_window(panel).index) == [D("2025-02-24"), D("2025-08-04")]


def test_data_checks_count_problems():
    dates = pd.bdate_range("2024-06-03", "2024-06-07")
    raw = pd.DataFrame({"Adj Close": [10.0, 10.0, 11.0, 11.0, 11.1], "Volume": [5, 0, 5, 5, 5], "Stock Splits": 0.0}, index=dates)
    got = uc.data_checks(raw, dates)
    assert (got["zero_volume_days"], got["zero_volume_share"], got["zero_return_days"]) == (1, 0.2, 2)
    assert got["moves_over_5pct"] == 1 and got["largest_move_date"] == D("2024-06-05").date()
    assert got["session_mismatches"] == 0
    assert uc.data_checks(raw.drop(dates[2]), dates)["session_mismatches"] == 1


@pytest.mark.parametrize("bounds, text", [
    ((0.01, 0.2), "sensitivity rose"), ((-0.2, -0.01), "fell"), ((-0.1, 0.1), "no clear change")])
def test_reading(bounds, text):
    assert uc.reading(*bounds) == text


def test_cper_tests_recover_known_gamma():
    dates = pd.bdate_range("2018-01-02", "2026-06-30")
    rng = np.random.default_rng(0)
    cols = ["semi_ret", "smh_ret", "spx_ret", "csi_ret", "usd_ret", "d_ust10"]
    panel = pd.DataFrame(rng.normal(0, 0.01, (len(dates), 6)), index=dates, columns=cols)
    post = dates >= D("2022-11-30")
    panel["cu_ret"] = 0.1 * panel["semi_ret"] + 0.3 * panel["semi_ret"] * post + rng.normal(0, 1e-5, len(dates))
    out = uc.cper_tests(panel)
    assert out.loc[["key", "check_no_tariff_window"], "estimate"].to_numpy() == pytest.approx([0.3, 0.3], abs=1e-3)
    assert out.filter(like="placebo", axis=0)["estimate"].to_numpy() == pytest.approx([0, 0], abs=1e-3)
    assert out.at["key", "n_dropped"] == 0
    # 25 February to 1 August 2025 holds 114 weekdays.
    assert out.at["check_no_tariff_window", "n_dropped"] == 114
