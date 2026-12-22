import numpy as np
import pandas as pd
import pytest

from copper_ai import model, report


def test_event_compounds_aligned_log_returns_once(monkeypatch):
    dates = ["2026-11-16", "2026-11-17"]
    monkeypatch.setattr(report, "EVENTS", {"example": dates})
    index = pd.to_datetime(dates)
    panel = pd.DataFrame({"cu_ret": [.02, -.01], "zn_ret": [.02, .03],
                          "semi_ret": [-.07, -.04], "n_shfe_days": [1, 1],
                          "us_session": pd.to_datetime(["2026-11-13", "2026-11-16"])}, index=index)
    window = report.event_returns(panel).loc["example"]
    assert window.us_end == pd.Timestamp("2026-11-16")
    assert window.cu_ret == pytest.approx(1)
    assert window.zn_ret == pytest.approx(5)
    assert window.semi_ret == pytest.approx(-11)
    with pytest.raises(KeyError):
        report.event_returns(panel.iloc[:1])
    panel.loc[index[0], "n_shfe_days"] = 2
    with pytest.raises(ValueError, match="aggregation"):
        report.event_returns(panel)


def test_post_interval_includes_covariance():
    rng = np.random.default_rng(68)
    dates = pd.bdate_range("2022-08-01", periods=180)
    cols = ["cu_ret", "zn_ret", "semi_ret", *model.CONTROLS]
    data = pd.DataFrame(rng.normal(size=(len(dates), len(cols))), index=dates, columns=cols)
    fit = model.main_regression(data)
    estimates = report.slopes(fit)
    terms = ["semi_ret", "semi_x_post"]
    se = np.sqrt(fit.cov_params().loc[terms, terms].to_numpy().sum())
    expected = fit.params[terms].sum()
    assert estimates["post"] == pytest.approx(expected)
    assert estimates["post_lo"] == pytest.approx(expected - 1.95996398454 * se)
    assert estimates["post_hi"] == pytest.approx(expected + 1.95996398454 * se)
