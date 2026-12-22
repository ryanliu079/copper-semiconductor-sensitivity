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
