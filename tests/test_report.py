import re

import pandas as pd
import pytest

from copper_ai import report
from copper_ai.paths import ROOT, TABLES


def test_report_uses_exactly_the_generated_values():
    used = set(re.findall(r"\\study([A-Za-z]+)", (ROOT / "reports/report.tex").read_text()))
    assert used <= set(report.values())


def test_generated_file_is_current():
    lines = (TABLES / "report_values.tex").read_text().splitlines()
    assert lines == [rf"\newcommand{{\study{k}}}{{{v}}}" for k, v in report.values().items()]


def test_values_match_the_recorded_result():
    v = report.values()
    assert (v["Main"], v["MainLo"], v["MainHi"]) == ("-0.100", "-0.168", "-0.032")
    assert (v["After"], v["AfterLo"], v["AfterHi"]) == ("-0.033", "-0.069", "+0.004")
    assert (v["WeekCu"], v["WeekZn"], v["WeekSemi"]) == ("-10.30", "-3.97", "-10.92")


@pytest.mark.parametrize("end, verdict", [("2027-01-29", "challenges"), (report.SAMPLE_END, "supports")])
def test_pdf_refuses_a_new_sample_or_verdict(tmp_path, end, verdict):
    pd.DataFrame({"end": [end]}, index=["copper_alone"]).to_csv(tmp_path / "robustness.csv")
    with pytest.raises(ValueError, match="wording"):
        report.build_pdf({"verdict": verdict}, tmp_path)


@pytest.mark.parametrize("table, key, updates, reason", [
    ("main_regression", "semi_x_post", {"coef": 0.010, "lower": -0.020, "upper": 0.040}, "relative decline"),
    ("main_regression", "semi_x_post", {"upper": 0.001}, "relative decline"),
    ("exploratory_cper", "key", {"lower": 0.01}, "CPER"),
    ("exploratory_cper_data_checks", "zero_volume_share", {"value": "0.03"}, "CPER liquidity"),
    ("exploratory_breaks", "cu - zn", {"p_value": 0.2}, "break timing"),
])
def test_changed_claims_block_publication(tmp_path, table, key, updates, reason):
    import shutil

    shutil.copytree(TABLES, tmp_path, dirs_exist_ok=True)
    path = tmp_path / f"{table}.csv"
    data = pd.read_csv(path, index_col=0)
    for col, value in updates.items():
        data.at[key, col] = value
    data.to_csv(path)
    values = tmp_path / "report_values.tex"
    original = values.read_bytes()
    with pytest.raises(ValueError, match=reason):
        report.build_pdf({"verdict": "challenges"}, tmp_path)
    assert values.read_bytes() == original


def test_appendix_matches_unrounded_estimates():
    report.check_narrative(TABLES)
    text = report.appendix_text()
    assert "tariff news) | +0.079 |" in text
    assert "Largest 1% of days dropped | +0.081 |" in text
    assert text == (ROOT / "reports/exploratory_appendix.md").read_text()
