import numpy as np
import pandas as pd
import pytest

from copper_ai import exploratory as ex
from copper_ai.model import KEY_TERM, main_regression


@pytest.fixture
def panel():
    rng = np.random.default_rng(3)
    idx = pd.bdate_range("2021-06-01", periods=700, name="date")
    cols = ["zn_ret", "al_ret", "pb_ret", "ni_ret", "sn_ret", "semi_ret", "spx_ret", "csi_ret", "usd_ret", "d_ust10"]
    p = pd.DataFrame(rng.normal(0, 0.01, (700, len(cols))), index=idx, columns=cols)
    return p.assign(cu_ret=rng.normal(0, 0.01, 700), n_shfe_days=1)


def test_add_metals_sums_only_the_interval():
    days = pd.bdate_range("2024-01-01", periods=5)
    daily = pd.DataFrame({"pb_ret": [1.0, 2.0, 4.0, 8.0, np.nan]}, index=days)
    p = pd.DataFrame({"n_shfe_days": [1, 2, 1]}, index=days[[1, 3, 4]])
    got = ex.add_metals(p, daily)["pb_ret"]
    assert got.iloc[:2].tolist() == [2.0, 12.0] and np.isnan(got.iloc[2])


def test_key_tests_split_the_main_result(panel):
    t = ex.basket_tests(panel)["estimate"]
    main = main_regression(panel).params[KEY_TERM]
    assert t["cu - basket4 (no zn)"] - t["zn - basket4 (no zn)"] == pytest.approx(main)


def test_missing_metal_drops_only_its_own_tests(panel):
    panel.iloc[10, panel.columns.get_loc("ni_ret")] = np.nan
    t = ex.basket_tests(panel)
    assert t.loc["ni alone", "n_dropped"] == 1 and t.loc["cu - basket5", "n_dropped"] == 1
    assert t.loc["pb alone", "n_dropped"] == 0 and t.loc["cu - basket without ni", "n_dropped"] == 0


def test_wald_path_matches_the_regression_code(panel):
    y = panel["cu_ret"] - panel["zn_ret"]
    _, path = ex.break_search(panel, y, draws=1)
    for t in path.index[[0, 200, -1]]:
        fit = main_regression(panel, cutoff=t)
        assert path.at[t, "gamma"] == pytest.approx(fit.params[KEY_TERM])
        assert path.at[t, "wald"] == pytest.approx(fit.tvalues[KEY_TERM] ** 2)


def test_finds_a_planted_break_and_not_an_absent_one(panel):
    post = np.arange(700) >= 400
    y = panel["cu_ret"] + 1.0 * panel["semi_ret"] * post
    found, _ = ex.break_search(panel, y, draws=99)
    assert abs(panel.index.get_loc(found["best_date"]) - 400) <= 15 and found["p_value"] == 0.01
    none, _ = ex.break_search(panel, panel["cu_ret"], draws=99)
    assert none["p_value"] > 0.05
