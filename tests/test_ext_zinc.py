import numpy as np
import pandas as pd
import pytest

from copper_ai import ext_zinc as z

COLS = ["semi_ret", "xli_ret", "pave_ret", "xlb_ret", "infra_ret", "spx_ret", "csi_ret", "usd_ret", "d_ust10",
        "cu", "zn", "al_ret", "pb_ret", "ni_ret", "sn_ret"]


@pytest.fixture
def panel():
    rng = np.random.default_rng(5)
    p = pd.DataFrame(rng.normal(0, 0.01, (900, len(COLS))), columns=COLS, index=pd.bdate_range("2020-01-01", periods=900))
    return p.assign(post=(np.arange(900) >= 450).astype(float), basket4=lambda q: q[["al_ret", "pb_ret", "ni_ret", "sn_ret"]].mean(axis=1))


def test_primary_has_the_five_tests_and_finds_a_planted_change(panel):
    panel["zn"] += 0.5 * panel.semi_ret * panel.post
    t = z.primary(panel).set_index("test")
    assert len(t) == 5 and set(t.dependent) == {"zn"}
    assert t.loc["semi with xli, pave, xlb added", "lower"] > 0.3
    assert t.loc["xli replaces semi", "lower"] < 0.1


def test_stock_change_is_dropped_across_a_definition_switch_or_when_stale():
    observed = pd.DatetimeIndex(["2022-09-30", "2022-11-04", "2022-11-11", "2022-12-02", "2022-12-09", "2022-12-16",
                                 "2024-02-23", "2024-03-01", "2024-03-08", "2024-03-15"])
    def ok(a, b):
        return bool(z.stock_ok([pd.Timestamp(a)], [pd.Timestamp(b)], observed)[0])
    assert ok("2022-11-04", "2022-11-11") and ok("2022-12-09", "2022-12-16") and ok("2024-02-23", "2024-03-01")
    assert ok("2024-03-08", "2024-03-15")
    assert not ok("2022-12-02", "2022-12-09") and not ok("2024-03-01", "2024-03-08")
    assert z.warrant(["2022-07-08", "2022-07-15", "2022-07-22"]).tolist() == [True, False, True]
    assert not ok("2022-10-21", "2022-10-28")  # stale: nothing published in the source in October 2022


def test_suitability_flags_a_control_whose_own_slope_moved(panel):
    panel["cu"] = panel["zn"] + panel["al_ret"]
    panel["zn"] += 0.8 * panel.semi_ret * panel.post
    s = z.suitability(panel).set_index("dependent")
    assert not s.loc["zn", "suitable"] and not s.loc["zn", "own_change_includes_zero"]
    assert s.loc["al", "correlation_ok"] and not s.loc["sn", "correlation_ok"]
