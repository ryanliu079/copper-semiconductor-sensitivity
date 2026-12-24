import pandas as pd
import pytest

from copper_ai import ext_report as r
from copper_ai.paths import TABLES

pytestmark = pytest.mark.skipif(not (TABLES / "ext_primary_all.csv").exists(), reason="run scripts/run_extensions.py first")


def test_every_value_used_in_the_report_exists():
    import re
    from copper_ai.paths import ROOT
    tex = (ROOT / "reports/supplementary_report.tex").read_text()
    tex = tex[tex.index(r"\begin{document}"):]
    keys, have = re.findall(r"\\(?:val|txt|ci|est)\{([^}]+)\}", tex), r.values()
    assert keys and not [k for k in keys if k not in have]


def test_narrative_guard_rejects_a_changed_result(tmp_path):
    for f in [*TABLES.glob("ext_*.csv"), TABLES / "ext_verdict.json"]:
        (tmp_path / f.name).write_bytes(f.read_bytes())
    r.check_narrative(tmp_path)
    p = pd.read_csv(tmp_path / "ext_primary_all.csv")
    p.loc[p.family == "F1", "p_holm"] = 0.01
    p.to_csv(tmp_path / "ext_primary_all.csv", index=False)
    with pytest.raises(ValueError, match="F1"):
        r.check_narrative(tmp_path)


def test_narrative_guard_rejects_a_swapped_lag_result(tmp_path):
    for f in [*TABLES.glob("ext_*.csv"), TABLES / "ext_verdict.json"]:
        (tmp_path / f.name).write_bytes(f.read_bytes())
    p = pd.read_csv(tmp_path / "ext_primary_all.csv")
    f3 = p[p.family == "F3"].set_index(["dependent", "freq"])
    a = p.index[(p.family == "F3") & (p.dependent == "cu") & (p.freq == "daily")][0]
    b = p.index[(p.family == "F3") & (p.dependent == "cu - basket4") & (p.freq == "weekly")][0]
    p.loc[a, "p_holm"], p.loc[b, "p_holm"] = f3.at[("cu - basket4", "weekly"), "p_holm"], f3.at[("cu", "daily"), "p_holm"]
    p.to_csv(tmp_path / "ext_primary_all.csv", index=False)
    with pytest.raises(ValueError, match="F3"):
        r.check_narrative(tmp_path)
