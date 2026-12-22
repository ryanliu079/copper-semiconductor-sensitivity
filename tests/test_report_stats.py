"""Hand-computed values on synthetic data: nothing here reads data/."""
import numpy as np
import pandas as pd
import pytest

from copper_ai import model, report_stats as rs


def make_panel(n=400, seed=1):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2022-03-01", periods=n, name="date")
    p = pd.DataFrame(index=idx)
    p["spx_ret"] = rng.normal(0, 0.01, n)
    p["semi_ret"] = 1.2 * p["spx_ret"] + rng.normal(0, 0.012, n)
    p["csi_ret"] = rng.normal(0, 0.012, n)
    p["usd_ret"] = rng.normal(0, 0.003, n)
    p["d_ust10"] = rng.normal(0, 0.05, n)
    p["zn_ret"] = rng.normal(0, 0.008, n)
    p["cu_ret"] = p["zn_ret"] + 0.2 * p["semi_ret"] + rng.normal(0, 0.008, n)
    p["post"] = (idx >= "2022-11-30").astype(int)
    p["n_shfe_days"] = 1
    return p


@pytest.fixture(scope="module")
def panel():
    return make_panel()


@pytest.fixture(scope="module")
def fit(panel):
    return model.main_regression(panel)


def test_incremental_r_squared_matches_two_independent_routes(panel, fit):
    # Route 1: residual sums of squares from numpy least squares on a design built here.
    y = (panel["cu_ret"] - panel["zn_ret"]).to_numpy()
    post = panel["post"].to_numpy(float)
    others = [np.ones(len(y)), post]
    for c in ("spx_ret", "csi_ret", "usd_ret", "d_ust10"):
        others += [panel[c].to_numpy(), panel[c].to_numpy() * post]
    semi = [panel["semi_ret"].to_numpy(), panel["semi_ret"].to_numpy() * post]

    def residual(target, columns):
        X = np.column_stack(columns)
        return target - X @ np.linalg.lstsq(X, target, rcond=None)[0]

    total = ((y - y.mean()) ** 2).sum()
    full = 1 - (residual(y, others + semi) ** 2).sum() / total
    without = 1 - (residual(y, others) ** 2).sum() / total
    got = rs.r_squared_split(fit)
    assert got["full"] == pytest.approx(full, rel=1e-8)
    assert got["without"] == pytest.approx(without, rel=1e-8)
    assert got["increment"] == pytest.approx(full - without, rel=1e-8)
    assert got["increment"] > 0.01

    # Route 2 (Frisch-Waugh): explained variation of y on the semi terms, both net of the others.
    y_net = residual(y, others)
    semi_net = [residual(s, others) for s in semi]
    explained = (y_net ** 2).sum() - (residual(y_net, semi_net) ** 2).sum()
    assert got["increment"] == pytest.approx(explained / total, rel=1e-8)


def test_post_sensitivity_uses_the_covariance_term(fit):
    got = rs.post_sensitivity(fit)
    V = fit.cov_params()
    a, b = "semi_ret", "semi_x_post"
    se = np.sqrt(V.loc[a, a] + V.loc[b, b] + 2 * V.loc[a, b])
    estimate = fit.params[a] + fit.params[b]
    assert got["estimate"] == pytest.approx(estimate)
    assert got["se"] == pytest.approx(se)
    assert got["lower"] == pytest.approx(estimate - 1.959964 * se, rel=1e-6)
    assert got["upper"] == pytest.approx(estimate + 1.959964 * se, rel=1e-6)


def test_report_stats_values(panel, fit):
    p = panel.copy()
    p.iloc[:3, p.columns.get_loc("n_shfe_days")] = 2
    # A 2017 value that must be ignored, then SD of {-1%, 0, 1%} = 1%.
    daily = pd.DataFrame(
        {"cu_ret": [0.5, -0.01, 0.0, 0.01]},
        index=pd.to_datetime(["2017-12-29", "2018-01-02", "2018-01-03", "2018-01-04"]),
    )
    rolling = pd.DataFrame({"coef": [0.1, 0.3, 0.2]}, index=pd.to_datetime(["2022-09-01", "2022-09-02", "2022-09-05"]))
    excluded = pd.DataFrame({"reason": [
        "usd missing at end",
        "usd missing at start; usd missing at end",
        "usd missing at start; ust10 missing at end",
        "trailing: no later common observation",
    ]})
    value = rs.report_stats(fit, fit, fit, p, excluded, daily, rolling)["value"]
    assert value["sd_cu_daily"] == pytest.approx(1.0)
    assert (value["rolling_peak"], value["rolling_peak_date"]) == (0.3, "2022-09-02")
    assert (value["n_excluded"], value["n_excluded_usd_only"], value["n_trailing"]) == (3, 2, 1)
    assert (value["n_two_day"], value["n_over_two_day"]) == (3, 0)
    # Weekdays from 1 March to 29 November 2022: 23+21+22+22+21+23+22+21+21 = 196.
    assert (value["n_obs"], value["n_pre"], value["n_post"]) == (400, 196, 204)
    pre = p.iloc[:196]
    assert value["corr_semi_spx_pre"] == pytest.approx(np.corrcoef(pre["semi_ret"], pre["spx_ret"])[0, 1])
    assert value["detectable_change_80pct_power"] == pytest.approx(2.8 * fit.bse["semi_x_post"])


@pytest.fixture
def daily():
    # Fri 9 to Wed 14 January 2026, five sessions with a weekend.
    idx = pd.to_datetime(["2026-01-08", "2026-01-09", "2026-01-12", "2026-01-13", "2026-01-14"])
    return pd.DataFrame({"cu_ret": np.log([1, 1, 1.1, 1.1, 0.5]), "zn_ret": np.log([1, 1, 0.9, 1.0, 1.0])}, index=idx)


@pytest.fixture
def semi():
    dates = ["2026-01-07", "2026-01-08", "2026-01-09", "2026-01-12", "2026-01-13", "2026-01-14"]
    return pd.Series([90.0, 100, 80, 120, 60, 999], index=pd.to_datetime(dates))


def test_case_returns_by_hand(daily, semi):
    # Mon 12 to Tue 13 January. The previous SHFE day (Fri 9) saw the Thu 8 US close at 100;
    # Tue 13 saw the Mon 12 US close at 120.
    row = rs.case_study_returns(daily, semi, [("x", "2026-01-12", "2026-01-13")], []).iloc[0]
    assert row["us_base_session"] == pd.Timestamp("2026-01-08")
    assert row["us_last_session"] == pd.Timestamp("2026-01-12")
    assert (row["shfe_sessions"], row["us_sessions"]) == (2, 2)
    assert row["cu_simple_pct"] == pytest.approx(21.0)  # 1.1 * 1.1
    assert row["cu_log_pct"] == pytest.approx(19.0620, abs=1e-4)
    assert row["zn_simple_pct"] == pytest.approx(-10.0)
    assert row["zn_log_pct"] == pytest.approx(-10.5361, abs=1e-4)
    assert row["semi_simple_pct"] == pytest.approx(20.0)
    assert row["semi_log_pct"] == pytest.approx(18.2322, abs=1e-4)


def test_case_returns_us_window_has_no_metals(daily, semi):
    row = rs.case_study_returns(daily, semi, [], [("x", "2026-01-09", "2026-01-13")]).iloc[0]
    assert row["semi_simple_pct"] == pytest.approx(-25.0)  # 80 to 60
    assert row["us_sessions"] == 2
    assert row[["cu_log_pct", "cu_simple_pct", "zn_log_pct", "zn_simple_pct"]].isna().all()


def test_case_returns_reject_bad_windows(daily, semi):
    with pytest.raises(KeyError):
        rs.case_study_returns(daily, semi, [("closed", "2026-01-10", "2026-01-12")], [])
    with pytest.raises(ValueError, match="previous session"):
        rs.case_study_returns(daily, semi, [("first day", "2026-01-08", "2026-01-08")], [])


def test_missing_metal_return_is_not_skipped(daily, semi):
    daily.loc["2026-01-12", "cu_ret"] = np.nan
    row = rs.case_study_returns(daily, semi, [("x", "2026-01-12", "2026-01-13")], []).iloc[0]
    assert np.isnan(row["cu_log_pct"]) and not np.isnan(row["zn_log_pct"])
