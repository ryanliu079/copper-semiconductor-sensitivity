"""Calendar alignment tests. All data are made up; expected values are worked by hand."""
import numpy as np
import pandas as pd
import pytest

from copper_ai.calendar_align import align, post_dummy, us_session_for_shfe_day

SHFE = ["cu_ret", "zn_ret", "al_ret", "au_ret"]
NAN = float("nan")


def D(*days):
    return pd.DatetimeIndex(days)


def T(day):
    return pd.Timestamp(day)


def shfe(days, cu):
    """Copper returns as given; the other metals are fixed multiples."""
    cu = np.array(cu, dtype=float)
    return pd.DataFrame({"cu_ret": cu, "zn_ret": 2 * cu, "al_ret": 3 * cu, "au_ret": -cu}, index=D(*days))


def csi(days, logs):
    return pd.DataFrame({"csi": np.exp(logs)}, index=D(*days))


def us(rows):
    """rows: date -> (log semi, 10y yield). Other levels are built from log semi."""
    x = pd.DataFrame(rows, index=["x", "ust10"]).T.astype(float)
    x.index = pd.to_datetime(x.index)
    return pd.DataFrame({"semi": np.exp(x.x), "spx": np.exp(x.x / 2), "usd": np.exp(-x.x),
                         "ust10": x.ust10, "smh": np.exp(3 * x.x)})


def mapped(shfe_days, us_days):
    return list(us_session_for_shfe_day(D(*shfe_days), D(*us_days)))


# --- mapping ---------------------------------------------------------------

def test_monday_maps_to_friday():
    assert mapped(["2024-06-10"], ["2024-06-06", "2024-06-07", "2024-06-10"]) == [T("2024-06-07")]


def test_no_earlier_session_is_nat():
    assert mapped(["2024-06-07"], ["2024-06-07"])[0] is pd.NaT


@pytest.mark.parametrize("before,after", [
    (("2024-03-08", "2024-03-07"), ("2024-03-12", "2024-03-11")),  # clocks go forward 10 Mar 2024
    (("2024-11-01", "2024-10-31"), ("2024-11-05", "2024-11-04")),  # clocks go back 3 Nov 2024
])
def test_mapping_across_us_dst(before, after):
    us_days = pd.bdate_range(before[1], after[0])
    assert mapped([before[0], after[0]], us_days) == [T(before[1]), T(after[1])]


# --- closures --------------------------------------------------------------

def test_golden_week_compounds_us_returns_into_first_shfe_day():
    # SHFE shut 1-7 Oct 2024. 30 Sep maps to Fri 27 Sep, 8 Oct maps to Mon 7 Oct.
    days = ["2024-09-30", "2024-10-08"]
    u = us({"2024-09-27": (0.00, 3.75), "2024-09-30": (0.01, 3.81), "2024-10-01": (0.03, 3.74),
            "2024-10-02": (0.02, 3.79), "2024-10-03": (0.05, 3.85), "2024-10-04": (0.04, 3.98),
            "2024-10-07": (0.08, 4.03)})
    panel, excluded = align(shfe(days, [0.01, 0.02]), csi(days, [0.0, 0.05]), u)
    assert list(panel.index) == [T("2024-10-08")] and excluded.empty
    row = panel.iloc[0]
    assert row.us_session == T("2024-10-07") and row.n_shfe_days == 1
    assert row[["cu_ret", "csi_ret", "semi_ret", "spx_ret", "usd_ret", "smh_ret", "d_ust10"]].tolist() == \
        pytest.approx([0.02, 0.05, 0.08, 0.04, -0.08, 0.24, 0.28])


def test_chinese_new_year():
    # SHFE shut 9-16 Feb 2024. 8 Feb maps to 7 Feb, 19 Feb maps to Fri 16 Feb.
    days = ["2024-02-08", "2024-02-19", "2024-02-20"]
    u = us({"2024-02-07": (0.00, 4.1), "2024-02-08": (0.01, 4.2), "2024-02-12": (0.02, 4.3),
            "2024-02-16": (0.06, 4.4)})  # 19 Feb is Presidents' Day
    panel, excluded = align(shfe(days, [0, 0.03, 0.01]), csi(days, [0, 0.01, 0.02]), u)
    assert list(panel.index) == [T("2024-02-19")]
    assert panel.semi_ret.iloc[0] == pytest.approx(0.06)
    # 20 Feb has no new US session and nothing after it to merge into.
    assert list(excluded.index) == [T("2024-02-20")]
    assert excluded.reason.iloc[0].startswith("trailing")
    assert excluded.start.iloc[0] == T("2024-02-19")


def test_us_holiday_merges_shfe_day_forward():
    # US shut Thu 4 Jul 2024: SHFE 4 and 5 Jul both map to 3 Jul, so 5 Jul joins Mon 8 Jul.
    days = ["2024-07-03", "2024-07-04", "2024-07-05", "2024-07-08"]
    u = us({"2024-07-02": (0.00, 4.4), "2024-07-03": (0.01, 4.3), "2024-07-05": (0.04, 4.2)})
    panel, excluded = align(shfe(days, [0, 0.01, 0.02, 0.04]), csi(days, [0, 0.01, 0.03, 0.07]), u)
    assert list(panel.index) == [T("2024-07-04"), T("2024-07-08")] and excluded.empty
    assert panel.n_shfe_days.tolist() == [1, 2]
    assert panel.cu_ret.tolist() == pytest.approx([0.01, 0.06])
    assert panel.zn_ret.tolist() == pytest.approx([0.02, 0.12])
    assert panel.csi_ret.tolist() == pytest.approx([0.01, 0.06])
    assert panel.semi_ret.tolist() == pytest.approx([0.01, 0.03])


def test_bond_only_holiday_merges():
    # Veterans Day, Mon 11 Nov 2024: stocks open, bonds and dollar blank.
    days = ["2024-11-11", "2024-11-12", "2024-11-13"]
    u = us({"2024-11-08": (0.00, 4.30), "2024-11-11": (0.02, NAN), "2024-11-12": (0.05, 4.43)})
    u.loc["2024-11-11", "usd"] = NAN
    panel, excluded = align(shfe(days, [0, 0.01, 0.02]), csi(days, [0, 0.01, 0.03]), u)
    assert list(panel.index) == [T("2024-11-13")] and excluded.empty
    row = panel.iloc[0]
    assert row.n_shfe_days == 2
    assert row[["cu_ret", "csi_ret", "semi_ret", "usd_ret", "d_ust10"]].tolist() == \
        pytest.approx([0.03, 0.03, 0.05, -0.05, 0.13])


def test_good_friday_yield_change_falls_into_next_session():
    # 29 Mar 2024: a yield is published but stocks are shut, so it is not a session.
    days = ["2024-03-29", "2024-04-01", "2024-04-02"]
    u = us({"2024-03-28": (0.00, 4.20), "2024-03-29": (0.00, 4.25), "2024-04-01": (0.01, 4.33)})
    u.loc["2024-03-29", ["semi", "spx", "smh"]] = NAN
    panel, excluded = align(shfe(days, [0, 0.01, 0.02]), csi(days, [0, 0, 0]), u)
    assert list(panel.index) == [T("2024-04-02")] and excluded.empty
    assert panel.d_ust10.iloc[0] == pytest.approx(0.13)
    assert panel.cu_ret.iloc[0] == pytest.approx(0.03)


# --- gaps ------------------------------------------------------------------

WEEK = ["2024-06-04", "2024-06-05", "2024-06-06", "2024-06-07"]


def week_us():
    return us({"2024-06-03": (0.00, 4.0), "2024-06-04": (0.01, 4.1), "2024-06-05": (0.03, 4.2),
               "2024-06-06": (0.06, 4.4)})


def week(u, cu=(0, 0.01, 0.02, 0.03)):
    return align(shfe(WEEK, cu), csi(WEEK, [0, 0.01, 0.03, 0.06]), u)


def test_dollar_only_gap_excludes_both_adjacent_intervals():
    u = week_us()
    u.loc["2024-06-04", "usd"] = NAN  # session of SHFE 5 Jun
    panel, excluded = week(u)
    assert list(panel.index) == [T("2024-06-07")]
    assert list(excluded.index) == [T("2024-06-05"), T("2024-06-06")]
    assert excluded.reason.tolist() == ["usd missing at end", "usd missing at start"]
    assert excluded.start.tolist() == [T("2024-06-04"), T("2024-06-05")]
    assert excluded.us_session.tolist() == [T("2024-06-04"), T("2024-06-05")]


def test_missing_futures_return_excludes_only_its_interval():
    panel, excluded = week(week_us(), cu=(0, 0.01, NAN, 0.03))
    assert list(panel.index) == [T("2024-06-05"), T("2024-06-07")]
    assert "cu_ret missing within interval" in excluded.reason.iloc[0]


def test_missing_smh_alone_does_not_exclude():
    u = week_us()
    u.loc["2024-06-04", "smh"] = NAN
    panel, excluded = week(u)
    assert len(panel) == 3 and excluded.empty
    assert panel.smh_ret.isna().tolist() == [True, True, False]


def test_missing_semi_or_csi_date_raises():
    u = week_us()
    u.loc["2024-06-04", "semi"] = NAN
    with pytest.raises(ValueError, match="semi"):
        week(u)
    with pytest.raises(ValueError, match="shanghai_levels"):
        align(shfe(WEEK, [0] * 4), csi(WEEK[:3], [0] * 3), week_us())


# --- whole-panel checks ----------------------------------------------------

def test_csi_uses_same_shanghai_date():
    panel, _ = week(week_us())
    assert panel.csi_ret.tolist() == pytest.approx([0.01, 0.02, 0.03])


def test_conservation():
    # Two months of 2024 with Golden Week, Columbus Day (bonds) and Labor Day (US).
    rng = np.random.default_rng(0)
    cn = pd.bdate_range("2024-08-20", "2024-10-31").difference(
        D("2024-09-16", "2024-09-17").union(pd.bdate_range("2024-10-01", "2024-10-07")))
    ny = pd.bdate_range("2024-08-19", "2024-10-30").difference(D("2024-09-02"))
    walk = lambda n: rng.normal(0, 0.01, n).cumsum()
    r = pd.DataFrame(rng.normal(0, 0.01, (len(cn), 4)), index=cn, columns=SHFE)
    c = pd.DataFrame({"csi": np.exp(walk(len(cn)))}, index=cn)
    u = pd.DataFrame({k: np.exp(walk(len(ny))) for k in ["semi", "spx", "usd", "ust10", "smh"]}, index=ny)
    u.loc["2024-10-14", ["usd", "ust10"]] = NAN
    panel, excluded = align(r, c, u)
    assert excluded.empty
    assert panel.n_shfe_days.sum() == len(cn) - 1  # the first date is the anchor
    # 3 Sep (Labor Day) and 15 Oct (Columbus Day) are merged forward.
    assert set(cn[1:].difference(panel.index)) == {T("2024-09-03"), T("2024-10-15")}
    total = panel.sum(numeric_only=True)
    for col in SHFE:
        assert total[col] == pytest.approx(r[col].iloc[1:].sum())
    assert total.csi_ret == pytest.approx(np.log(c.csi.iloc[-1] / c.csi.iloc[0]))
    for k in ["semi", "spx", "usd", "smh"]:
        assert total[f"{k}_ret"] == pytest.approx(np.log(u[k].iloc[-1] / u[k].iloc[0]))
    assert total.d_ust10 == pytest.approx(u.ust10.iloc[-1] - u.ust10.iloc[0])


@pytest.mark.parametrize("cutoff,expected", [("2022-11-30", [0, 1, 1]), ("2022-12-01", [0, 0, 1])])
def test_post_dummy(cutoff, expected):
    post = post_dummy(D("2022-11-29", "2022-11-30", "2022-12-01"), cutoff)
    assert post.tolist() == expected and post.dtype.kind == "i"
