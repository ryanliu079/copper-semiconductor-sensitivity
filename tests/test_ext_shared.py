import numpy as np
import pandas as pd
import pytest

from copper_ai import ext_data as d
from copper_ai import ext_download as ed
from copper_ai import ext_stats as s
from copper_ai.model import main_regression


def fake(T=400, seed=1):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2022-01-03", periods=T, name="date")
    cols = ["cu_ret", "zn_ret", "semi_ret", "spx_ret", "csi_ret", "usd_ret", "d_ust10"]
    p = pd.DataFrame(rng.normal(0, 0.01, (T, len(cols))), index=idx, columns=cols)
    return p.assign(post=(idx >= "2022-11-30").astype(float))


def test_fit_matches_the_frozen_model():
    p = fake()
    got = s.contrast(s.fit(p.cu_ret - p.zn_ret, s.design(p, ["semi_ret"])), {"semi_ret_x_post": 1})
    want = main_regression(p)
    assert got["estimate"] == pytest.approx(want.params["semi_x_post"])
    assert got["se"] == pytest.approx(want.bse["semi_x_post"])


def test_wild_p_uses_the_same_t_statistic_and_is_uniform_enough():
    ps = [s.wild_p(p.cu_ret, s.design(p, ["semi_ret"]), {"semi_ret_x_post": 1}, draws=199)
          for p in (fake(120, k).assign(post=lambda q: (np.arange(len(q)) > 60).astype(float)) for k in range(200))]
    assert 0.01 < np.mean(np.array(ps) < 0.05) < 0.10


def test_wild_p_finds_a_large_effect():
    p = fake()
    y = p.cu_ret + 2 * p.semi_ret * p.post
    assert s.wild_p(y, s.design(p, ["semi_ret"]), {"semi_ret_x_post": 1}, draws=199) == pytest.approx(1 / 200)


def test_adjustments():
    p = [0.01, 0.04, 0.03, 0.5]
    assert s.holm(p) == pytest.approx([0.04, 0.09, 0.09, 0.5])
    assert s.bh(p) == pytest.approx([0.04, 0.16 / 3, 0.16 / 3, 0.5])


def test_power_at_mde_is_80_percent():
    assert s.power(2.8, 1.0) == pytest.approx(0.80, abs=0.005)


def test_last_before_is_strict_unless_same_day():
    x = pd.Series([1.0, 2.0], index=pd.to_datetime(["2024-01-02", "2024-01-04"]))
    q = pd.to_datetime(["2024-01-02", "2024-01-04", "2024-01-05"])
    got = d.last_before(x, q, same_day=False)
    assert np.isnan(got[0]) and got[1:].tolist() == [1.0, 2.0]
    assert d.last_before(x, q, same_day=True).tolist() == [1.0, 2.0, 2.0]


def test_parse_lme():
    html = "<td>02. January 2018</td><td>3,375.50</td><td>3,340.00</td><td>182,050</td><td>03. January 2018</td><td>-</td><td>3,300.00</td><td>181,000</td>"
    got = ed.parse_lme(html)
    assert got.loc["2018-01-02"].tolist() == [3375.5, 3340.0, 182050] and np.isnan(got.loc["2018-01-03", "cash"])


def _levels(dates):
    base = pd.DataFrame({c: np.arange(len(dates)) + 10.0 for c in ("semi", "spx", "usd", "ust10", "csi")}, index=dates)
    return base.assign(us_session=dates - pd.Timedelta(days=1))


def test_endpoints_skip_incomplete_days_empty_weeks_and_a_partial_final_week():
    dates = pd.DatetimeIndex(["2024-01-04", "2024-01-05", "2024-01-11", "2024-01-12", "2024-01-26", "2024-01-29"])
    levels = _levels(dates)
    levels.loc["2024-01-12", "usd"] = np.nan
    got = d.endpoints(levels, "weekly", dates[-1])
    assert got.strftime("%m-%d").tolist() == ["01-05", "01-11", "01-26"]  # no 15-19 Jan week; 29 Jan week is partial


def test_between_sums_futures_and_does_not_overlap():
    dates = pd.bdate_range("2024-01-01", periods=6)
    daily = pd.DataFrame({"cu_ret": [9.0, 1.0, 2.0, 4.0, 8.0, 16.0]}, index=dates)
    out = d.between(_levels(dates).iloc[[0, 2, 5]], daily)
    assert out["cu_ret"].tolist() == [3.0, 28.0] and out["n_shfe_days"].tolist() == [2, 3]
    assert out["semi_ret"].tolist() == pytest.approx([np.log(12 / 10), np.log(15 / 12)])
