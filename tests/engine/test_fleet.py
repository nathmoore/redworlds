"""Tests for the electric share of a fleet (src/redworlds/engine/fleet.py)."""

import pandas as pd
import pytest

from redworlds.engine.fleet import electric_share_of_fleet

YEARS = range(2025, 2101)


def _flat(value: float) -> pd.Series:
    return pd.Series(value, index=YEARS)


def test_a_level_fleet_turns_over_one_vehicle_in_life_a_year() -> None:
    """With every sale electric, a tenth of a fleet whose vehicles last ten years is electric after one year."""
    share = electric_share_of_fleet(_flat(100.0), _flat(1.0), life=10.0, start_share=0.0)

    assert share[2026] == pytest.approx(0.1)
    assert share[2027] == pytest.approx(0.19)


def test_the_fleet_ends_at_the_share_of_sales() -> None:
    share = electric_share_of_fleet(_flat(100.0), _flat(0.4), life=10.0, start_share=0.0)

    assert share[2100] == pytest.approx(0.4, abs=1e-3)
    assert share.is_monotonic_increasing


def test_a_growing_fleet_goes_electric_sooner() -> None:
    growing = pd.Series([100.0 * 1.03 ** (year - 2025) for year in YEARS], index=YEARS)

    level = electric_share_of_fleet(_flat(100.0), _flat(1.0), life=15.0, start_share=0.05)
    grown = electric_share_of_fleet(growing, _flat(1.0), life=15.0, start_share=0.05)

    assert grown[2035] > level[2035]


def test_a_fleet_that_shrinks_faster_than_it_is_scrapped_buys_nothing() -> None:
    halved = pd.Series([100.0, 50.0], index=[2025, 2026])

    share = electric_share_of_fleet(halved, pd.Series(1.0, index=halved.index), life=10.0, start_share=0.2)

    assert share[2026] == pytest.approx(0.2 * 100.0 * 0.9 / 50.0)


@pytest.mark.parametrize(
    ("fleet", "sales", "life", "start"),
    [(100.0, 0.5, 0.5, 0.0), (100.0, 1.5, 10.0, 0.0), (100.0, 0.5, 10.0, -0.1), (0.0, 0.5, 10.0, 0.0)],
)
def test_impossible_fleets_are_refused(fleet: float, sales: float, life: float, start: float) -> None:
    with pytest.raises(ValueError, match="must"):
        electric_share_of_fleet(_flat(fleet), _flat(sales), life, start)
