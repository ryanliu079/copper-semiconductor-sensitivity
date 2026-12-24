import numpy as np
import pandas as pd
import pytest
from statsmodels.tsa.stattools import adfuller
from statsmodels.tsa.vector_ar.vecm import coint_johansen

from copper_ai import ext_longrun as lr


def walk(rng, T=200, drift=0.0):
    return pd.Series(np.cumsum(rng.normal(drift, 1, T)), index=pd.date_range("2000-01-01", periods=T, freq="MS"))


def test_adf_matches_statsmodels():
    x = walk(np.random.default_rng(0)).to_numpy()
    for k in (0, 1, 3):
        assert lr._adf_t(x[:, None], k)[0] == pytest.approx(adfuller(x, maxlag=k, regression="n", autolag=None, result_object=False)[0])


@pytest.mark.parametrize("model", list(lr.GH_MODELS))
def test_break_residuals_match_least_squares(model):
    rng = np.random.default_rng(1)
    y, x = walk(rng).to_numpy(), walk(rng).to_numpy()
    step = (np.arange(200) >= 80).astype(float)
    Z = [np.ones(200), step, x] + ([x * step] if model == "C/S" else []) + ([np.arange(200)] if model == "C/T" else [])
    Z = np.column_stack(Z)
    want = y - Z @ np.linalg.lstsq(Z, y, rcond=None)[0]
    np.testing.assert_allclose(lr._resid_on_break(y[:, None], x[:, None], 80, model)[:, 0], want, atol=1e-8)


def test_engle_granger_size_and_power():
    rng = np.random.default_rng(2)
    null = [lr.engle_granger(walk(rng, drift=0.1), walk(rng, drift=0.1))["p"] < 0.05 for _ in range(200)]
    assert 0.01 <= np.mean(null) <= 0.11
    x = walk(rng)
    assert lr.engle_granger(2 * x + rng.normal(0, 1, 200), x)["p"] < 0.01


def test_gregory_hansen_size():
    rng = np.random.default_rng(3)
    p = [lr.gregory_hansen(walk(rng, 120), walk(rng, 120), "C", draws=99, seed=i, step=5)["p"] for i in range(100)]
    assert np.mean(np.array(p) <= 0.05) <= 0.12


@pytest.mark.parametrize("model", list(lr.GH_MODELS))
def test_gregory_hansen_finds_a_planted_shift(model):
    rng = np.random.default_rng(4)
    x = walk(rng)
    y = x + 15 * (np.arange(200) >= 120) + rng.normal(0, 1, 200)
    got = lr.gregory_hansen(y, x, model, draws=99)
    assert got["p"] == pytest.approx(0.01)
    assert abs(x.index.get_loc(pd.Timestamp(got["best_date"])) - 120) <= 5


def test_simulated_null_keeps_drift():
    rng = np.random.default_rng(5)
    y, x = walk(rng, 300, 0.5).to_numpy(), walk(rng, 300, -0.5).to_numpy()
    Y, X = lr.simulate_null(y, x, 400, rng)
    assert np.diff(Y, axis=0).mean() == pytest.approx(np.diff(y).mean(), abs=0.03)
    assert np.diff(X, axis=0).mean() == pytest.approx(np.diff(x).mean(), abs=0.03)


def test_drift_alone_creates_level_correlation():
    rng = np.random.default_rng(6)
    y, x = walk(rng, 300, 0.4).to_numpy(), walk(rng, 300, 0.4).to_numpy()
    assert np.median(lr.random_walk_correlations(y, x, 500)) > 0.8
    assert abs(np.median(lr.random_walk_correlations(y, x, 500, drift=False))) < 0.2


def test_integration_labels():
    rng = np.random.default_rng(7)
    w = walk(rng, 300)
    got = lr.integration(pd.DataFrame({"walk": w, "noise": pd.Series(rng.normal(size=300), index=w.index)}))
    assert got.at["walk", "is_i1"] and not got.at["noise", "is_i1"]


def test_trace_matches_statsmodels_with_lags():
    rng = np.random.default_rng(8)
    pair = np.column_stack([walk(rng), walk(rng)])
    for k in (1, 3):
        np.testing.assert_allclose(lr._trace(pair, k), coint_johansen(pair, 0, k).trace_stat, rtol=1e-6)


@pytest.mark.parametrize("lags", [0, 1])
def test_trace_size_and_power(lags):
    rng = np.random.default_rng(9)
    reject = [lr._trace(np.column_stack([walk(rng), walk(rng)]), lags)[0] > lr.JOHANSEN_5PCT[0] for _ in range(400)]
    assert 0.02 <= np.mean(reject) <= 0.10
    x = walk(rng).to_numpy()
    assert lr._trace(np.column_stack([x, x + rng.normal(size=200)]), lags)[0] > 30


def test_ineligible_pairs_are_skipped_and_a_primary_one_stops_the_run():
    order = pd.DataFrame({"is_i1": [True, False]}, index=["cu", "semi"])
    assert not lr.eligible(order, "cu", "semi")
    with pytest.raises(ValueError, match="semi not I"):
        lr.eligible(order, "cu", "semi", primary=True)
    assert lr.eligible(order.assign(is_i1=True), "cu", "semi", primary=True)
