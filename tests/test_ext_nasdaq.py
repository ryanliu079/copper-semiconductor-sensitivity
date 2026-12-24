import numpy as np
import pandas as pd
import pytest

from copper_ai import ext_nasdaq as q


@pytest.fixture
def p():
    rng = np.random.default_rng(5)
    idx = pd.bdate_range("2021-01-01", periods=900, name="date")
    x = pd.DataFrame(rng.normal(0, 0.01, (900, 4)), index=idx, columns=["spx_ret", "csi_ret", "usd_ret", "d_ust10"])
    x["ndx_ret"] = x["spx_ret"] + rng.normal(0, 0.003, 900)
    x["comp_ret"] = x["ndx_ret"] + rng.normal(0, 0.001, 900)
    x["semi_ret"] = x["ndx_ret"] + rng.normal(0, 0.01, 900)
    x["post"] = (np.arange(900) >= 450).astype(float)
    x["cu"] = 0.1 * x.spx_ret + x.post * 0.4 * x.ndx_ret + rng.normal(0, 1e-5, 900)
    return x.assign(**{"cu - basket4": rng.normal(0, 0.01, 900)})


def test_joint_model_puts_a_planted_technology_effect_on_nasdaq(p):
    t = q.primary(q.exposures(p, "daily"))
    assert len(t) == 6
    cu = t[t.dependent == "cu"].set_index("test")["estimate"]
    assert cu["N2 gamma_NDX"] == pytest.approx(0.4, abs=2e-3) and cu["N2 gamma_SOX"] == pytest.approx(0, abs=2e-3)


def test_vif_matches_its_definition(p):
    X = p[["ndx_ret", "spx_ret", "semi_ret"]]
    others = np.column_stack([np.ones(len(X)), X[["spx_ret", "semi_ret"]]])
    y = X["ndx_ret"].to_numpy()
    e = y - others @ np.linalg.lstsq(others, y, rcond=None)[0]
    r2 = 1 - e @ e / ((y - y.mean()) ** 2).sum()
    assert q.vif(X)["ndx_ret"] == pytest.approx(1 / (1 - r2))


def test_condition_number_is_one_for_orthogonal_columns():
    X = pd.DataFrame({"a": [1.0, -1, 1, -1], "b": [1.0, 1, -1, -1]})
    assert q.condition_number(X) == pytest.approx(1)


def test_joint_test_sees_the_change(p):
    t = q.joint_equity(p, "daily").set_index(["model", "dependent"])["p"]
    assert t["N2", "cu"] < 1e-6 and t["N2", "cu - basket4"] > 0.001


def test_rolling_values_equal_a_direct_window(p):
    corr, roll = q.rolling(p.iloc[:300], window=252)
    assert len(corr) == 49
    assert corr["SOX"].iloc[-1] == pytest.approx(np.corrcoef(p.cu.iloc[48:300], p.semi_ret.iloc[48:300])[0, 1])
    X = np.column_stack([np.ones(252), p[["ndx_ret", "spx_ret", "csi_ret", "usd_ret", "d_ust10"]].iloc[48:300]])
    want = np.linalg.lstsq(X, p.cu.iloc[48:300].to_numpy(), rcond=None)[0][1]
    assert roll[roll.factor == "NDX"]["estimate"].iloc[-1] == pytest.approx(want)
