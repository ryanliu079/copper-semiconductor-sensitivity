import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.sandwich_covariance import cov_nw_groupsum
from copper_ai.transmission_data import ends, panel, prices
from copper_ai.transmission import project


def test_dst_and_midnight():
    sh = pd.DatetimeIndex(["2023-03-11 00:55", "2023-03-13 23:55"], tz="Asia/Shanghai")
    assert list(ends(sh, 5)) == [
        pd.Timestamp("2023-03-10 12:00"),
        pd.Timestamp("2023-03-13 12:00"),
    ]
    utc = pd.DatetimeIndex(["2023-03-10 16:59", "2023-03-13 15:59"], tz="UTC")
    assert ends(utc, 1).equals(ends(sh, 5))


def test_missing_bar_or_contract_change_breaks_window():
    idx = pd.date_range("2022-11-29 09:35", periods=8, freq="5min")
    c = pd.DataFrame(
        dict(
            cu=np.arange(1.0, 9.0), contract="cu2301", date=pd.Timestamp("2022-11-30")
        ),
        index=idx,
    )
    us = c.cu.copy()
    r = panel(c, us, us)
    assert len(r) == 1 and r.iloc[0].post == 1
    np.testing.assert_allclose(r.iloc[0].semi30, np.log(4))
    assert panel(c, us.drop(idx[4]), us).empty
    c.loc[idx[-1], "contract"] = "cu2302"
    assert panel(c, us, us).empty
    assert np.isnan(prices(pd.DataFrame({"volume": [0], "close": [1]})).iloc[0])


def test_project_matches_explicit_interactions_and_group_hac():
    rng = np.random.default_rng(120)
    day = np.repeat(np.arange(90), 3)
    idx = (
        pd.Timestamp("2021-01-01 10:00")
        + pd.to_timedelta(day, unit="D")
        + pd.to_timedelta(np.arange(270) % 3 * 5, unit="min")
    )
    z = pd.DataFrame(
        rng.normal(size=(len(idx), 6)),
        columns=["semi", "cu", "spy", "cu5", "cu15", "cu30"],
        index=idx,
    )
    z["post"] = (day >= 60).astype(float)
    row = project(z, "semi", "cu").iloc[0]
    x = np.column_stack(
        [z[["semi", "cu", "spy"]], pd.get_dummies(idx.minute, dtype=float)]
    )
    fit = sm.OLS(
        z.cu5.values, np.column_stack([x, x * z.post.to_numpy()[:, None]])
    ).fit()
    cov = cov_nw_groupsum(fit, int(row.lags), day, use_correction=False)
    np.testing.assert_allclose(
        [row.change, row.change_se], [fit.params[6], np.sqrt(cov[6, 6])], atol=1e-12
    )


def test_clock_requires_immediately_prior_session_and_exact_quotes(monkeypatch):
    from copper_ai import transmission_data as td

    d = pd.DatetimeIndex(["2023-01-03", "2023-01-04", "2023-01-05"])
    sessions = pd.DataFrame(
        {
            "evening": pd.to_datetime(["2022-12-30", "2023-01-03", "2023-01-04"]),
            "day_ret": [1.0, 2.0, 3.0],
        },
        index=d,
    )
    quotes = pd.Series(
        np.arange(10.0, 19.0),
        index=pd.DatetimeIndex(
            [
                day + pd.Timedelta(t)
                for day in d
                for t in ["09:35:00", "13:05:00", "16:00:00"]
            ]
        ),
    )
    monkeypatch.setattr(td, "us", lambda symbol: quotes.iloc[:-1])
    result = td.clock_panel(sessions)
    assert result.cu.tolist() == [2.0]
    np.testing.assert_allclose(result.semi_gap, [np.log(13 / 12)])
    np.testing.assert_allclose(result.semi_full, [np.log(15 / 12)])
