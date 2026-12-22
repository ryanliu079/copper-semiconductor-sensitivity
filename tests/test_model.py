"""Synthetic data only: nothing here reads data/."""
import numpy as np
import pandas as pd
import pytest

from copper_ai import model

GAMMA = 0.08


def make_panel(n=2200, gamma=GAMMA, noise=0.004, seed=0):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2018-01-02", periods=n, name="date")
    post = (idx >= "2022-11-30").astype(float)
    p = pd.DataFrame(index=idx)
    p["spx_ret"] = rng.normal(0, 0.01, n)
    p["semi_ret"] = 1.2 * p["spx_ret"] + rng.normal(0, 0.012, n)
    p["smh_ret"] = p["semi_ret"] + rng.normal(0, 0.002, n)
    p["csi_ret"] = rng.normal(0, 0.012, n)
    p["usd_ret"] = rng.normal(0, 0.003, n)
    p["d_ust10"] = rng.normal(0, 0.05, n)
    for c in ("zn_ret", "al_ret", "au_ret"):
        p[c] = 0.2 * p["csi_ret"] + rng.normal(0, 0.008, n)
    # MA(1) noise so the HAC correction has something to do.
    e = rng.normal(0, noise, n + 1)
    p["cu_ret"] = (
        p["zn_ret"] + 0.0002 + 0.03 * p["semi_ret"] + gamma * p["semi_ret"] * post + 0.0001 * post
        + 0.05 * p["spx_ret"] + 0.10 * p["spx_ret"] * post - 0.2 * p["usd_ret"] + 0.01 * p["d_ust10"]
        + e[1:] + 0.4 * e[:-1]
    )
    return p


@pytest.fixture(scope="module")
def panel():
    return make_panel()


@pytest.fixture(scope="module")
def checks(panel):
    return model.robustness(panel)


@pytest.mark.parametrize("T, lags", [(100, 4), (252, 4), (2000, 7), (2200, 7)])
def test_lag_rule(T, lags):
    assert model.nw_lags(T) == lags


def test_recovers_gamma_exactly_without_noise():
    res = model.main_regression(make_panel(noise=0.0))
    assert res.params["semi_x_post"] == pytest.approx(GAMMA, abs=1e-10)
    assert res.params["spx_ret_x_post"] == pytest.approx(0.10, abs=1e-10)
    assert res.params["usd_ret"] == pytest.approx(-0.2, abs=1e-10)


def test_recovers_gamma_with_noise(panel):
    res = model.main_regression(panel)
    assert abs(res.params["semi_x_post"] - GAMMA) < 3 * res.bse["semi_x_post"]
    assert list(res.params.index) == [
        "const", "semi_ret", "semi_x_post", "post", *model.CONTROLS,
        *[f"{c}_x_post" for c in model.CONTROLS],
    ]


@pytest.mark.parametrize("lags", [None, 5, 0])
def test_hac_matches_hand_written_newey_west(panel, lags):
    res = model.main_regression(panel, lags=lags)
    post = (panel.index >= "2022-11-30").astype(float)
    base = np.column_stack([np.ones(len(panel)), panel[["semi_ret", *model.CONTROLS]]])
    X = np.column_stack([base, base * post[:, None]])  # different column order on purpose
    y = (panel["cu_ret"] - panel["zn_ret"]).to_numpy()
    XtX_inv = np.linalg.inv(X.T @ X)
    b = XtX_inv @ X.T @ y
    u = X * (y - X @ b)[:, None]
    L = 7 if lags is None else lags
    S = u.T @ u
    for j in range(1, L + 1):
        G = u[j:].T @ u[:-j]
        S += (1 - j / (L + 1)) * (G + G.T)
    se = np.sqrt(np.diag(XtX_inv @ S @ XtX_inv))
    k = 7  # semi_ret x post
    assert res.params["semi_x_post"] == pytest.approx(b[k], rel=1e-8)
    assert res.bse["semi_x_post"] == pytest.approx(se[k], rel=1e-8)
    row = model.summarise(res).loc["semi_x_post"]
    assert row["lower"] == pytest.approx(b[k] - 1.959963984540054 * se[k], rel=1e-8)
    assert row["upper"] == pytest.approx(b[k] + 1.959963984540054 * se[k], rel=1e-8)
    assert row["lags"] == L


def test_interactions_reproduce_separate_regressions(panel):
    full = model.main_regression(panel).params
    names = ["const", "semi_ret", *model.CONTROLS]
    shifts = ["post", "semi_x_post", *[f"{c}_x_post" for c in model.CONTROLS]]

    def ols(p):
        X = np.column_stack([np.ones(len(p)), p[names[1:]]])
        return np.linalg.lstsq(X, p["cu_ret"] - p["zn_ret"], rcond=None)[0]

    before = panel.index < "2022-11-30"
    np.testing.assert_allclose(full[names], ols(panel[before]), rtol=1e-7)
    np.testing.assert_allclose(full[names].to_numpy() + full[shifts].to_numpy(), ols(panel[~before]), rtol=1e-7)


def test_post_starts_at_first_observation_on_or_after_cutoff(panel):
    def first_post(p, cutoff):
        X = model.main_regression(p, cutoff=cutoff).model.data.orig_exog
        return X.index[X["post"] == 1][0]

    assert first_post(panel, "2022-11-30") == pd.Timestamp("2022-11-30")
    gap = panel.drop(pd.Timestamp("2022-11-30"))
    assert first_post(gap, "2022-11-30") == pd.Timestamp("2022-12-01")


def test_cutoff_outside_sample_raises(panel):
    with pytest.raises(ValueError, match="one side"):
        model.main_regression(panel, cutoff="2040-01-01")
    with pytest.raises(ValueError, match="one side"):
        model.main_regression(panel, cutoff="2018-01-01")


def test_summary_sample_info(panel):
    s = model.summarise(model.main_regression(panel))
    assert (s["n"] == 2200).all() and (s["lags"] == 7).all()
    assert (s["start"] == panel.index[0]).all() and (s["end"] == panel.index[-1]).all()


def test_robustness_rows(panel, checks):
    assert list(checks.index) == [
        "placebo_2020-01-01", "placebo_2021-01-01", "break_2025-01-01", "aluminium_base",
        "copper_alone", "drop_largest_1pct", "smh_factor", "five_lags", "cutoff_2022-12-01",
    ]
    assert not checks.isna().any().any()
    main = model.main_regression(panel)
    assert checks.loc["five_lags", "estimate"] == pytest.approx(main.params["semi_x_post"])
    assert checks.loc["five_lags", "lags"] == 5
    expected = {
        "break_2025-01-01": {"cutoff": "2025-01-01"},
        "cutoff_2022-12-01": {"cutoff": "2022-12-01"},
        "aluminium_base": {"base": "al_ret"},
        "copper_alone": {"base": None},
        "smh_factor": {"factor": "smh_ret"},
    }
    for label, kwargs in expected.items():
        gamma = model.main_regression(panel, **kwargs).params["semi_x_post"]
        assert checks.loc[label, "estimate"] == pytest.approx(gamma), label
    assert (checks["lags"].drop("five_lags") == checks["n"].drop("five_lags").map(model.nw_lags)).all()


def test_placebos_use_only_pre_chatgpt_dates(panel, checks):
    placebo = checks.filter(like="placebo", axis=0)
    assert (placebo["end"] < pd.Timestamp("2022-11-30")).all()
    assert (placebo["n"] == (panel.index < "2022-11-30").sum()).all()
    # Corrupting every later row must leave the placebos unchanged.
    changed = panel.copy()
    changed.loc["2022-11-30":, "cu_ret"] += 1.0
    after = model.robustness(changed).filter(like="placebo", axis=0)
    pd.testing.assert_frame_equal(after, placebo)


@pytest.mark.parametrize("n, dropped", [(2200, 22), (2150, 22), (700, 7), (2101, 22)])
def test_one_percent_drop_count(n, dropped):
    p = make_panel(n)
    kept = model.drop_largest(p)
    size = (p["cu_ret"] - p["zn_ret"]).abs()
    assert len(p) - len(kept) == dropped
    assert size.drop(kept.index).min() >= size[kept.index].max()


def test_drop_row_reports_count(checks):
    assert checks.loc["drop_largest_1pct", "n"] == 2178
    assert checks.loc["drop_largest_1pct", "n_dropped"] == 22


def test_missing_smh_affects_only_the_smh_check(panel, checks):
    p = panel.copy()
    p.iloc[[3, 50, 1500], p.columns.get_loc("smh_ret")] = np.nan
    out = model.robustness(p)
    assert out.loc["smh_factor", "n"] == 2197 and out.loc["smh_factor", "n_dropped"] == 3
    pd.testing.assert_frame_equal(out.drop("smh_factor"), checks.drop("smh_factor"))


@pytest.mark.parametrize("column", ["cu_ret", "zn_ret", "semi_ret", *model.CONTROLS])
@pytest.mark.parametrize("value", [np.nan, np.inf])
def test_bad_values_raise(panel, column, value):
    p = panel.copy()
    p.iloc[10, p.columns.get_loc(column)] = value
    for fn in (model.main_regression, model.robustness, model.rolling_sensitivity):
        with pytest.raises(ValueError, match="missing or infinite"):
            fn(p)


def test_nan_in_aluminium_raises_in_robustness(panel):
    p = panel.copy()
    p.iloc[10, p.columns.get_loc("al_ret")] = np.nan
    with pytest.raises(ValueError, match="al_ret"):
        model.robustness(p)


def test_unsorted_or_duplicated_dates_raise(panel):
    for p in (panel.iloc[::-1], pd.concat([panel, panel.iloc[-1:]])):
        with pytest.raises(ValueError, match="sorted and unique"):
            model.main_regression(p)


def test_differenced_coefficients_are_copper_minus_zinc(panel):
    # OLS is linear in the dependent variable. Copper alone must not bring zinc in as a regressor.
    copper = model.main_regression(panel, base=None)
    zinc = model.main_regression(panel.assign(cu_ret=panel["zn_ret"]), base=None)
    diff = model.main_regression(panel)
    np.testing.assert_allclose(diff.params, copper.params - zinc.params, atol=1e-10)
    assert list(copper.params.index) == list(diff.params.index)
    assert copper.model.endog_names == "cu_ret"


def test_collinear_regressors_raise(panel):
    with pytest.raises(ValueError, match="collinear"):
        model.main_regression(panel.assign(spx_ret=2 * panel["semi_ret"]))
    with pytest.raises(ValueError, match="collinear"):
        model.main_regression(panel.assign(csi_ret=0.0))


def test_rolling_sensitivity(panel):
    p = panel.iloc[:300]
    out = model.rolling_sensitivity(p, window=252)
    assert len(out) == 49
    assert out.index[0] == p.index[251] and out.index[-1] == p.index[-1]
    last = p.iloc[-252:]
    X = np.column_stack([np.ones(252), last[["semi_ret", *model.CONTROLS]]])
    b = np.linalg.lstsq(X, last["cu_ret"] - last["zn_ret"], rcond=None)[0]
    assert out["coef"].iloc[-1] == pytest.approx(b[1], rel=1e-8)
    np.testing.assert_allclose(out["upper"] - out["coef"], 1.959963984540054 * out["se"])
    # Later data must not alter earlier windows.
    pd.testing.assert_frame_equal(model.rolling_sensitivity(p.iloc[:260]), out.iloc[:9])


def test_rolling_too_short_raises(panel):
    with pytest.raises(ValueError, match="window"):
        model.rolling_sensitivity(panel.iloc[:251])


@pytest.mark.parametrize(
    "gamma, lower, upper, placebos, outcome, position, flagged",
    [
        (0.08, 0.02, 0.14, (0.01, -0.02), "supports", "includes", []),
        (0.10, 0.06, 0.14, (0.01, 0.02), "supports", "above", []),
        (0.05, 0.01, 0.09, (0.0, 0.0), "supports", "includes", []),  # gamma exactly 0.05
        (0.049, 0.01, 0.09, (0.0, 0.0), "leaves open", "includes", []),  # just under
        (0.08, 0.0, 0.16, (0.0, 0.0), "leaves open", "includes", []),  # L exactly 0
        (0.08, -0.01, 0.17, (0.0, 0.0), "leaves open", "includes", []),
        (0.10, 0.05, 0.15, (0.0, 0.0), "supports", "includes", []),  # L exactly 0.05
        (0.125, 0.06, 0.19, (0.09375, 0.0), "leaves open", "above", [0]),  # exactly 0.75
        (0.125, 0.06, 0.19, (0.0, 0.0937), "supports", "above", []),  # just under 0.75
        (0.125, 0.06, 0.19, (0.2, 0.1), "leaves open", "above", [0, 1]),
        (0.125, 0.06, 0.19, (-0.2, 0.0), "supports", "above", []),  # opposite sign
        (0.01, -0.02, 0.04, (0.0, 0.0), "challenges", "below", []),
        (0.02, 0.01, 0.03, (0.05, 0.0), "challenges", "below", [0]),  # flag does not block
        (0.02, -0.01, 0.05, (0.0, 0.0), "leaves open", "includes", []),  # U exactly 0.05
        (-0.05, -0.08, -0.02, (0.1, 0.0), "challenges", "below", []),  # no flag if gamma < 0
        (0.0, -0.06, 0.06, (0.1, 0.0), "leaves open", "includes", []),  # no flag if gamma = 0
    ],
)
def test_verdict(gamma, lower, upper, placebos, outcome, position, flagged):
    assert model.verdict(gamma, lower, upper, placebos) == {
        "verdict": outcome, "interval_vs_0.05": position, "comparable_placebos": flagged,
    }


def test_verdict_labels_and_bad_input(checks):
    placebos = pd.Series({"2020": 0.09, "2021": 0.0})
    assert model.verdict(0.1, 0.05, 0.15, placebos)["comparable_placebos"] == ["2020"]
    for args in [
        (0.1, 0.05, 0.15, [0.0]),
        (0.1, 0.05, 0.15, [0.0, np.nan]),
        (np.nan, 0.05, 0.15, [0.0, 0.0]),
        (0.2, 0.05, 0.15, [0.0, 0.0]),
    ]:
        with pytest.raises(ValueError):
            model.verdict(*args)
