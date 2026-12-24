import numpy as np
import pytest

from copper_ai import ext_breaks as b


def data(breaks, T=300, seed=1):
    rng = np.random.default_rng(seed)
    X = np.column_stack([np.ones(T), rng.normal(size=(T, 2))])
    slope = np.zeros(T)
    for i, at in enumerate(breaks):
        slope[at:] = 2 * (-1) ** i
    return X[:, 1] * slope + rng.normal(0, 0.5, T), X


def test_segment_ssr_matches_lstsq():
    y, X = data([])
    ssr = b.segment_ssr(y, X, 45) * (y @ y)
    want = np.linalg.lstsq(X[20:120], y[20:120], rcond=None)[1][0]
    assert ssr[20, 119] == pytest.approx(want) and np.isinf(ssr[20, 60])


def test_dynamic_programme_matches_brute_force():
    y, X = data([100, 200], T=90, seed=2)
    got = b.multiple_breaks(y, X, max_breaks=2, share=0.2)
    s = b.segment_ssr(y, X, 18) * (y @ y)
    brute = min(s[0, i - 1] + s[i, j - 1] + s[j, 89] for i in range(18, 55) for j in range(i + 18, 73))
    assert got.at[2, "ssr"] == pytest.approx(brute)


@pytest.mark.parametrize("planted", [[], [150], [100, 200]])
def test_bic_recovers_planted_breaks(planted):
    out = b.multiple_breaks(*data(planted))
    found = out.loc[out.chosen, "breaks"].iloc[0]
    assert len(found) == len(planted) and all(abs(f - p) <= 4 for f, p in zip(found, planted))
