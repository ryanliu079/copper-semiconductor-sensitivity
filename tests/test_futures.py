"""Futures return construction tests on small hand-computed tables."""
import numpy as np
import pandas as pd
import pytest

from copper_ai.futures import same_contract_returns, select_contracts, shfe_returns

DAYS = pd.to_datetime(["2025-11-03", "2025-11-04", "2025-11-05", "2025-11-06"])


def table(**contracts):
    """contract=(closes, open interests), one value per day. Settle is deliberately far from close."""
    return pd.concat(
        [pd.DataFrame({"contract": code, "date": DAYS[: len(close)], "close": close, "settle": 7.0,
                       "volume": 1, "open_interest": oi}) for code, (close, oi) in contracts.items()],
        ignore_index=True)


@pytest.fixture
def rolling():
    # cu2601 overtakes on day 2, so it is first selected on day 3. Crosses the delivery year.
    return table(cu2601=([200.0, 210.0, 231.0, 231.0], [10, 60, 70, 80]),
                 cu2512=([100.0, 110.0, 121.0, 133.1], [50, 40, 30, 20]))


def test_selection_uses_prior_session_open_interest(rolling):
    sel = select_contracts(rolling)
    assert pd.isna(sel.iloc[0])
    assert sel.iloc[1:].tolist() == ["cu2512", "cu2601", "cu2601"]
    assert isinstance(sel.index, pd.DatetimeIndex) and sel.index.name == "date"


def test_roll_day_uses_new_contracts_own_previous_close(rolling):
    ret = same_contract_returns(rolling, select_contracts(rolling))
    assert np.isnan(ret.iloc[0])
    # day 3 is ln(231/210), not ln(231/110) across contracts
    np.testing.assert_allclose(ret.iloc[1:], [np.log(110 / 100), np.log(231 / 210), 0.0], atol=1e-12)


def test_uses_close_not_settlement(rolling):
    before = same_contract_returns(rolling, select_contracts(rolling))
    changed = rolling.assign(settle=np.arange(len(rolling)) + 1.0)
    pd.testing.assert_series_equal(before, same_contract_returns(changed, select_contracts(changed)))
    assert before.iloc[1] == pytest.approx(np.log(1.1))


@pytest.mark.parametrize("bad", [np.nan, 0.0, -5.0])
def test_unusable_close_gives_nan_without_bridging(bad):
    t = table(cu2601=([100.0, bad, 110.0, 121.0], [5, 5, 5, 5]))
    ret = same_contract_returns(t, select_contracts(t))
    assert ret.isna().tolist() == [True, True, True, False]
    assert ret.iloc[3] == pytest.approx(np.log(1.1))


def test_absent_row_is_a_gap_when_product_traded():
    t = table(cu2601=([100.0, 105.0, 110.0, 121.0], [9, 9, 9, 9]), cu2602=([50.0] * 4, [1] * 4))
    t = t[~((t["contract"] == "cu2601") & (t["date"] == DAYS[2]))]
    ret = same_contract_returns(t, pd.Series("cu2601", index=DAYS))
    assert ret.isna().tolist() == [True, False, True, True]


def test_tie_goes_to_nearest_delivery_across_year_end():
    t = table(cu2601=([1.0] * 4, [5] * 4), cu2512=([1.0] * 4, [5] * 4))
    assert select_contracts(t).iloc[1:].tolist() == ["cu2512"] * 3


def test_row_order_does_not_matter(rolling):
    shuffled = rolling.sample(frac=1, random_state=0)
    pd.testing.assert_series_equal(select_contracts(rolling), select_contracts(shuffled))


def test_shfe_returns_keeps_products_apart_and_rejects_duplicates():
    t = table(cu2601=([100.0, 110.0], [1, 1]), zn2601=([100.0, 120.0], [9, 9]),
              al2601=([100.0, 130.0], [1, 1]), au2602=([100.0, 140.0], [1, 1]))
    out = shfe_returns(t)
    assert out.columns.tolist() == ["cu_ret", "zn_ret", "al_ret", "au_ret"]
    np.testing.assert_allclose(out.iloc[1], np.log([1.1, 1.2, 1.3, 1.4]))
    with pytest.raises(ValueError, match="duplicate"):
        shfe_returns(pd.concat([t, t.iloc[[0]]]))
    with pytest.raises(ValueError, match="no au"):
        shfe_returns(t[t["contract"] != "au2602"])


def test_session_missing_for_one_product_is_not_bridged():
    days = pd.to_datetime(["2024-06-11", "2024-06-12", "2024-06-13", "2024-06-14"])
    rows = [
        {"contract": f"{p}2408", "date": d, "close": 100.0 + i, "settle": 1.0, "volume": 1, "open_interest": 10}
        for p in ("cu", "zn", "al", "au") for i, d in enumerate(days)
        if not (p == "cu" and i == 1)
    ]
    out = shfe_returns(pd.DataFrame(rows))
    # hole on day 2: no close on day 2, no previous close on day 3
    assert out["cu_ret"].notna().tolist() == [False, False, False, True]
    assert out["zn_ret"].notna().tolist() == [False, True, True, True]
