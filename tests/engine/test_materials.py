"""Tests for steel and cement by tonnes (src/redworlds/engine/materials.py)."""

import pandas as pd
import pymrio
import pytest

from redworlds.engine.io_tables import recalculate_from_technical_coefficients
from redworlds.engine.materials import (
    StockCurve,
    flat_build_speed,
    production_path,
    rule_production,
    set_product_output,
    stock_after,
    wanted_stock,
)

CURVE = StockCurve(ceiling=30.0, half_income=8000.0, steepness=2.5, lifetime=60.0)


def _output(mrio: pymrio.IOSystem) -> pd.Series:
    """Output by (region, product) of a calculated system."""
    assert mrio.x is not None
    return mrio.x.iloc[:, 0]


def _purchases(mrio: pymrio.IOSystem) -> pd.DataFrame:
    """The A table of a system that has one."""
    assert mrio.A is not None
    return mrio.A


def _drivers(incomes: list[float], population: float = 1.0) -> pd.DataFrame:
    years = range(2024, 2024 + len(incomes))
    return pd.DataFrame({"income": incomes, "population": population}, index=years)


def test_wanted_stock_is_half_the_ceiling_at_the_half_income_and_levels_off() -> None:
    assert wanted_stock(8000.0, CURVE) == pytest.approx(15.0)
    assert wanted_stock(1000.0, CURVE) < 0.5
    assert 29.0 < wanted_stock(80000.0, CURVE) < 30.0


def test_stock_wears_out_and_is_added_to() -> None:
    assert stock_after(pd.Series([10.0, 10.0]), lifetime=10.0) == pytest.approx(19.0)
    assert stock_after(pd.Series([0.0]), lifetime=10.0, stock=100.0) == pytest.approx(90.0)


def test_a_finished_region_only_replaces_what_wears_out() -> None:
    assert rule_production(stock=30.0, wanted=30.0, speed=0.1, lifetime=60.0) == pytest.approx(0.5)
    assert rule_production(stock=100.0, wanted=10.0, speed=0.5, lifetime=60.0) == 0.0


def test_a_fast_builder_peaks_and_falls_and_a_slow_one_does_not() -> None:
    """The dial: same incomes, same curve, two speeds, two shapes."""
    drivers = _drivers([2000.0 * 1.05**i for i in range(80)])
    fast = production_path(drivers, CURVE, flat_build_speed(0.10, drivers), stock=1.0)
    slow = production_path(drivers, CURVE, flat_build_speed(0.008, drivers), stock=1.0)

    assert fast.max() > 2.0 * slow.max()
    assert fast.iloc[-1] < 0.6 * fast.max()
    assert slow.iloc[-1] > 0.9 * slow.max()


def test_the_gap_to_the_rule_closes_year_by_year() -> None:
    drivers = _drivers([80000.0] * 3, population=2.0)
    speeds = flat_build_speed(0.0, drivers)
    plain = production_path(drivers, CURVE, speeds, stock=0.0)
    with_gap = production_path(drivers, CURVE, speeds, stock=0.0, gap_per_head=1.0, gap_fade=0.5)

    assert plain.tolist() == [0.0, 0.0, 0.0]
    assert with_gap.iloc[0] == pytest.approx(1.0)  # two people, half of one tonne each
    assert with_gap.iloc[1] == pytest.approx(0.5 + 1.0 / 60.0)  # and replacing what the first year made


def test_a_speed_that_changes_with_the_years_can_be_passed_in() -> None:
    """The build speed is any series over the years, so a fuller rule needs no change here."""
    drivers = _drivers([8000.0] * 2)
    made = production_path(drivers, CURVE, pd.Series({2024: 0.0, 2025: 0.1}), stock=0.0)
    assert made.tolist() == pytest.approx([0.0, 1.5])


def test_set_product_output_meets_every_target_after_the_solve(test_mrio: pymrio.IOSystem) -> None:
    regions = list(test_mrio.get_regions())[:3]
    sector = list(test_mrio.get_sectors())[3]
    output = _output(test_mrio)
    ratios = dict(zip([(region, sector) for region in regions], (0.5, 1.0, 1.7), strict=True))
    targets = {cell: ratio * output[cell] for cell, ratio in ratios.items()}

    changed, factors = set_product_output(test_mrio, targets)
    solved = recalculate_from_technical_coefficients(changed)

    for cell, target in targets.items():
        assert _output(solved)[cell] == pytest.approx(target)
    assert factors[(regions[0], sector)] < 1.0 < factors[(regions[2], sector)]


def test_set_product_output_leaves_the_original_and_other_rows_alone(test_mrio: pymrio.IOSystem) -> None:
    cell = (test_mrio.get_regions()[0], test_mrio.get_sectors()[3])
    before = _purchases(test_mrio).copy()
    changed, factors = set_product_output(test_mrio, {cell: 0.8 * _output(test_mrio)[cell]})

    pd.testing.assert_frame_equal(_purchases(test_mrio), before)
    pd.testing.assert_frame_equal(_purchases(changed).drop(index=[cell]), before.drop(index=[cell]), check_dtype=False)
    assert _purchases(changed).loc[cell].sum() == pytest.approx(factors[cell] * before.loc[cell].sum())


def test_set_product_output_refuses_a_negative_output(test_mrio: pymrio.IOSystem) -> None:
    cell = (test_mrio.get_regions()[0], test_mrio.get_sectors()[3])
    with pytest.raises(ValueError, match="no positive factor"):
        set_product_output(test_mrio, {cell: -1.0})
