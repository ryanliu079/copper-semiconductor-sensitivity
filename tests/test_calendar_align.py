"""Calendar alignment tests. Implement alongside copper_ai.calendar_align."""
import pytest

pytestmark = pytest.mark.skip(reason="calendar_align not implemented yet")


def test_monday_shfe_maps_to_friday_us():
    ...


def test_mapping_stable_across_us_dst_change():
    ...


def test_golden_week_us_returns_compound_into_first_shfe_day():
    ...


def test_us_holiday_leaves_shfe_day_with_zero_us_return():
    ...


def test_csi300_uses_same_shanghai_date():
    ...
