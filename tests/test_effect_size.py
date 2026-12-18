from copper_ai.effect_size import price_effect, sensitivity_table


def test_baseline_matches_notion_example():
    # $10bn / $40m per MW = 250 MW; x 35 t = 8,750 t; / 28 Mt / 0.5 = 0.0625%
    assert abs(price_effect() - 0.000625) < 1e-9


def test_table_has_full_grid():
    assert len(sensitivity_table()) == 27
