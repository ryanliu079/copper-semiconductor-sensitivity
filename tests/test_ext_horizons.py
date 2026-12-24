import numpy as np
import pandas as pd
import pytest

from copper_ai import ext_data as d
from copper_ai import ext_horizons as h
from copper_ai import ext_stats as s

REG = ["semi_ret", "spx_ret", "csi_ret", "usd_ret", "d_ust10"]


def fake(index, seed=0, noise=0.001):
    rng = np.random.default_rng(seed)
    p = pd.DataFrame(rng.normal(0, 0.01, (len(index), 5)), index=index, columns=REG)
    p["post"] = (p.index >= "2022-11-30").astype(float)
    for dep in h.DEPENDENTS:
        p[dep] = rng.normal(0, noise, len(p))
    return p.assign(semi_next=p.semi_ret.shift(-1), spx_next=p.spx_ret.shift(-1))


def test_cumulative_lag_contrast_recovers_a_planted_delay():
    p = fake(pd.bdate_range("2020-01-01", "2025-12-31"), noise=1e-6)
    moved = 0.1 * p.semi_ret + p.post * (0.2 * p.semi_ret.shift(1) + 0.3 * p.semi_ret.shift(3))
    p["cu"] = moved.fillna(0) + p["cu"]
    out = h.f3({"daily": p}, {"daily": 5})
    first = out["ext_f3_primary"].set_index("dependent").loc["cu"]
    assert first["estimate"] == pytest.approx(0.5, abs=1e-3) and first["n"] == len(p) - 5
    lags = out["ext_f3_lags"].query("dependent == 'cu'").set_index("quantity")["estimate"]
    assert lags["lag 0 change"] == pytest.approx(0, abs=1e-3)
    assert lags["lag 3 change"] == pytest.approx(0.3, abs=1e-3)
    assert lags["cumulative post slope"] == pytest.approx(0.6, abs=1e-3)
    assert lags["lead 1 post slope"] == pytest.approx(0, abs=1e-3)


def test_next_session_is_one_us_session_not_the_next_row():
    days = pd.bdate_range("2024-01-01", periods=5)
    us = pd.DataFrame({"semi": np.exp([0.0, 1, 3, 6, 10]), "spx": np.exp([0.0, 2, 4, 8, 16])}, index=days)
    us.loc[pd.Timestamp("2024-01-06")] = np.nan  # not a session
    mapped = pd.Series(days[[0, 3, 4]], index=days[[1, 3, 4]] + pd.Timedelta(days=1))  # rows two sessions apart
    got = d.next_session(mapped, us)
    assert got["semi_next"].iloc[:2].tolist() == pytest.approx([1, 4]) and got["semi_next"].isna().iloc[2]
    assert got["spx_next"].iloc[:2].tolist() == pytest.approx([2, 8])


def test_lead_and_lags_come_from_the_right_rows():
    p = fake(pd.bdate_range("2024-01-01", periods=10))
    q, _, _ = h.lagged(p, 2, lead=True)
    assert len(q) == 7
    assert q["semi_lead1"].iloc[0] == p["semi_ret"].iloc[3] and q["semi_lag2"].iloc[0] == p["semi_ret"].iloc[0]


def _panels(seed=3):
    days = pd.bdate_range("2018-01-01", "2026-11-30")
    ends = lambda rule: pd.DatetimeIndex(pd.Series(days, index=days).groupby(days.to_period(rule)).max())
    return {"daily": fake(days, seed), "weekly": fake(ends("W-SUN"), seed + 1), "monthly": fake(ends("M"), seed + 2)}


def test_bootstrap_point_estimate_matches_ols():
    panels = _panels()
    est = h.horizon_draws(panels, draws=3)
    for f, p in panels.items():
        b = s.fit(p["cu - zn"], s.design(p, ["semi_ret"])).params
        j = h.DEPENDENTS.index("cu - zn")
        assert est[f][0][0, j] == pytest.approx(b["semi_ret"])
        assert est[f][0][1, j] - est[f][0][0, j] == pytest.approx(b["semi_ret_x_post"])


def test_draws_equal_ols_on_the_same_repeated_months_at_every_frequency():
    panels = _panels()
    months = pd.period_range("2018-01", "2026-11", freq="M")
    counts = h.block_counts(59, 48, 1, np.random.default_rng(s.SEED))[0]
    est = h.horizon_draws(panels, draws=1)
    for f, p in panels.items():
        times = counts[months.get_indexer(p.index.to_period("M"))].astype(int)
        again = p.iloc[np.repeat(np.arange(len(p)), times)]
        X = s.design(again, ["semi_ret"]).to_numpy()
        b = np.linalg.lstsq(X, again["cu"].to_numpy(), rcond=None)[0]
        assert est[f][1][0, 0, 0] == pytest.approx(b[2])
        assert est[f][1][0, 1, 0] - est[f][1][0, 0, 0] == pytest.approx(b[7])


def test_blocks_stay_on_their_side_of_the_break():
    c = h.block_counts(10, 7, 50, np.random.default_rng(1))
    assert (c[:, :10].sum(axis=1) == 10).all() and (c[:, 10:].sum(axis=1) == 7).all()


def test_placebos_use_only_data_before_the_break(monkeypatch):
    monkeypatch.setattr(d, "post", lambda p, cutoff: (p.index >= cutoff).astype(float) * pd.Series(1.0, p.index))
    p = fake(pd.bdate_range("2018-01-01", "2026-11-30"))
    out = h.f1_placebos({"daily": p})
    assert list(out.columns[:3]) == ["dependent", "freq", "cutoff"] and "status" in out
    assert (out["end"] < pd.Timestamp("2022-11-30").date()).all() and len(out) == 10


def test_primary_rows_are_the_four_in_the_spec():
    panels = _panels()
    table = h.f1_primary(h.f1_all(panels))
    assert sorted(zip(table.dependent, table.freq)) == sorted((a, b) for a in h.PRIMARY for b in ("weekly", "monthly"))
    assert table["wild_p"].notna().all()
