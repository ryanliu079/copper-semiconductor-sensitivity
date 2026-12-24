"""Checks on the real data. Skipped when the raw files are not on this machine."""
import numpy as np
import pandas as pd
import pytest

from copper_ai import ext_data as d
from copper_ai import ext_download as ed
from copper_ai.paths import DATA_PROCESSED

pytestmark = pytest.mark.skipif(
    not (list(ed.RAW_EXT.glob("*/COMPLETE")) and (DATA_PROCESSED / "panel.csv").exists()), reason="raw data not present")


def test_daily_panel_reproduces_the_original():
    old = pd.read_csv(DATA_PROCESSED / "panel.csv", index_col="date", parse_dates=True)
    new = d.panel("daily")
    assert new.index.equals(old.index)
    for c in ["cu_ret", "zn_ret", "al_ret", "semi_ret", "spx_ret", "csi_ret", "usd_ret", "smh_ret", "d_ust10", "post"]:
        np.testing.assert_allclose(new[c], old[c], atol=1e-12)


@pytest.mark.parametrize("freq", ["weekly", "monthly"])
def test_periods_join_up_without_overlap_or_look_ahead(freq):
    p = d.panel(freq)
    assert (p["start"].iloc[1:].to_numpy() == p.index[:-1].to_numpy()).all()
    assert (p["us_session"] < p.index).all()
    assert p["post"].is_monotonic_increasing and 0 < p["post"].mean() < 1
