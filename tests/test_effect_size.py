import pandas as pd
import pytest

from copper_ai.effect_size import price_effect, sensitivity_table, write_effect_size_table

# Worked by hand: capex / cost per MW x t per MW / 28 Mt / elasticity, in percent.
EXPECTED_PCT = {
    "Baseline": 0.0625,  # 250 MW, 8,750 t
    "Higher cost per MW": 0.0416667,  # 166.67 MW, 5,833.3 t
    "Lower cost per MW": 0.125,  # 500 MW, 17,500 t
    "Lower copper intensity": 0.0446429,  # 6,250 t
    "Higher copper intensity": 0.0892857,  # 12,500 t
    "Higher total elasticity": 0.03125,  # 8,750 t, elasticity 1
    "Lower total elasticity": 0.125,  # 8,750 t, elasticity 0.25
    "Joint low effect": 0.0148810,  # 4,166.7 t, elasticity 1
    "Joint high effect": 0.3571429,  # 25,000 t, elasticity 0.25
}


def test_baseline_matches_notion_example():
    # $10bn / $40m per MW = 250 MW; x 35 t = 8,750 t; / 28 Mt / 0.5 = 0.0625%
    assert abs(price_effect() - 0.000625) < 1e-9


def test_table_matches_hand_computed_values():
    table = sensitivity_table().set_index("case")
    assert list(table.index) == list(EXPECTED_PCT)
    assert table["price_effect_pct"].to_dict() == pytest.approx(EXPECTED_PCT, abs=1e-7)
    assert table.loc["Baseline", "extra_copper_t"] == pytest.approx(8750)
    assert table.loc["Joint high effect", "extra_copper_t"] == pytest.approx(25000)


def test_single_factor_rows_change_only_one_input():
    table = sensitivity_table().set_index("case")
    inputs = table[["cost_per_mw_usd_m", "copper_t_per_mw", "elasticity_sum"]]
    changed = inputs.ne(inputs.loc["Baseline"]).sum(axis=1)
    assert changed.tolist() == [0] + [1] * 6 + [3, 3]


def test_every_varied_row_is_labelled_illustrative():
    basis = sensitivity_table().set_index("case")["basis"]
    assert basis["Baseline"] == "project baseline"
    assert (basis.drop("Baseline") == "illustrative assumption").all()


def test_csv_is_written(tmp_path):
    path = write_effect_size_table(tmp_path / "tables")
    assert path == tmp_path / "tables" / "effect_size.csv"
    saved = pd.read_csv(path).set_index("case")["price_effect_pct"]
    assert saved.to_dict() == pytest.approx(EXPECTED_PCT, abs=5.1e-6)
