import numpy as np
import pandas as pd
import pytest

from copper_ai import ext_data as d
from copper_ai import ext_download as ed

D = pd.Timestamp


def test_yuan_uses_the_last_fixing_before_each_date():
    fx = pd.Series([7.0, 7.1, np.nan, 7.3], index=pd.to_datetime(["2024-01-01", "2024-01-02", "2024-01-03", "2024-01-04"]))
    rows = pd.DataFrame({"start": pd.to_datetime(["2024-01-02", "2024-01-03"])}, index=pd.to_datetime(["2024-01-03", "2024-01-05"]))
    got = d.yuan(rows, fx)
    # A fixing dated on the Shanghai date itself is in the next window; a blank fixing is skipped.
    assert got.tolist() == pytest.approx([np.log(7.1 / 7.0), np.log(7.3 / 7.1)])


def test_london_window_needs_a_fix_on_both_dates():
    px = pd.Series([100.0, 110.0, 99.0], index=pd.to_datetime(["2024-01-02", "2024-01-03", "2024-01-05"]))
    rows = pd.DataFrame({"start": pd.to_datetime(["2024-01-02", "2024-01-03"])}, index=pd.to_datetime(["2024-01-03", "2024-01-04"]))
    got = d.lme_window(rows, "zn", px)
    assert got.iloc[0] == pytest.approx(np.log(1.1)) and np.isnan(got.iloc[1])


real = pytest.mark.skipif(not (list(ed.RAW_EXT.glob("*/COMPLETE")) and list(ed.RAW_FX.glob("*/COMPLETE"))),
                          reason="raw data not present")


@real
def test_each_yuan_fixing_belongs_to_the_rows_us_session():
    from copper_ai import ext_zinc_parts as z

    p = z.panel()
    fx = d.yuan_fixings()
    used = fx.index[fx.index.searchsorted(p.index, side="left") - 1]
    assert (pd.DatetimeIndex(used) == pd.DatetimeIndex(p["us_session"])).all()
    assert len(p) > 0.95 * len(d.panel("daily"))


@real
def test_the_parts_add_up_to_shanghai_zinc():
    from copper_ai import ext_zinc_parts as z

    p = z.panel()
    np.testing.assert_allclose(p["zn_ret"], p["yuan"] + p["lme_zn"] + p["zn_prem"], atol=1e-15)
    t = z.parts(p).query("model == 'as planned'").set_index(["sample", "quantity", "dependent"])["estimate"]
    for sample in ("full", *z.CRISIS):
        for q in ("gamma", "pre slope", "post slope"):
            total = sum(t[(sample, q, k)] for k in ("yuan", "lme_zn", "zn_prem"))
            assert total == pytest.approx(t[(sample, q, "zn_ret")], abs=1e-12)


@real
def test_regimes_are_known_before_the_day():
    from copper_ai import ext_zinc_parts as z

    p = z.panel()
    a = z.regimes(p)
    shocked = p.copy()
    last_pre = shocked.index[shocked["post"] == 0][-1]
    shocked.loc[last_pre, ["spx_ret", "d_ust10"]] *= -50  # changes later labels, never its own
    corr = lambda q: q["spx_ret"].rolling(63).corr(q["d_ust10"]).shift(1)
    assert corr(p).loc[last_pre] == corr(shocked).loc[last_pre]
    assert a["n"].sum() == corr(p).notna().sum() * 2
