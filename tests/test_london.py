import pandas as pd
import numpy as np
import statsmodels.api as sm
from copper_ai.london import london_returns, compare


def test_no_holiday_bridge():
    dates = pd.to_datetime(["2023-05-05", "2023-05-09", "2023-05-10"])
    prices = pd.DataFrame({"cash": [100.0, 105.0, 106.0]}, index=dates)
    result = london_returns(prices, dates)
    assert result.cash.isna().tolist() == [True, True, False]
    np.testing.assert_allclose(result.cash.iloc[-1], np.log(106 / 105))


def test_paired_direction_and_hac():
    rng = np.random.default_rng(5)
    d = pd.bdate_range("2022-07-01", periods=200)
    names = "semi_remaining spy_remaining semi_late spy_late semi_gap spy_gap semi_early spy_early lme cash shfe".split()
    p = pd.DataFrame(rng.normal(size=(len(d), len(names))), index=d, columns=names)
    p["semi_full"] = p.semi_gap + p.semi_remaining
    p["lme"] = p.shfe * 0.9 + p.lme * 0.1
    out = compare(p).set_index(["window", "metal"])
    row = out.loc["late", "lme_minus_shfe"]
    X = sm.add_constant(p[["semi_late", "spy_late"]])
    X = X.join(X.mul((d >= "2022-11-30").astype(float), axis=0).add_suffix("_post"))
    fit = sm.OLS(p.lme - p.shfe, X).fit(
        cov_type="HAC", cov_kwds={"maxlags": int(row.lags)}
    )
    np.testing.assert_allclose(
        [row.change_lo, row.change_hi], fit.conf_int().loc["semi_late_post"], atol=1e-12
    )
    for m in ["shfe", "lme", "cash", "lme_minus_shfe"]:
        np.testing.assert_allclose(
            out.loc["add_full", m].change,
            out.loc["add_gap", m].change + out.loc["add_remaining", m].change,
            atol=1e-12,
        )
