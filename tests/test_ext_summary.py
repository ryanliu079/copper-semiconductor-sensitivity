import pandas as pd
import pytest

from copper_ai.ext_summary import overall


def table(readings, est=0.1):
    return pd.DataFrame({"family": "F1", "dependent": ["cu", "cu", "b", "b"], "freq": ["weekly", "monthly"] * 2,
                         "estimate": est, "reading": readings, "mde80": [0.1, 0.2, 0.3, 0.4]})


PLACEBOS = pd.DataFrame({"dependent": ["cu", "cu"], "freq": ["weekly"] * 2, "estimate": [0.01, 0.02]})


@pytest.mark.parametrize("readings,want", [
    (["rise"] + ["left open"] * 3, "supported"),
    (["meaningful rise challenged"] * 4, "challenged"),
    (["meaningful rise challenged"] * 3 + ["left open"], "left open"),
])
def test_verdict(readings, want):
    assert overall(table(readings), PLACEBOS)["verdict"] == want


def test_comparable_placebo_blocks_support():
    p = PLACEBOS.assign(estimate=[0.01, 0.08])
    got = overall(table(["rise"] + ["left open"] * 3), p)
    assert got["verdict"] == "left open" and got["rises_with_comparable_placebo"] == ["cu, weekly"]
