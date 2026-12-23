"""Tests for the worlds a tape is solved in (src/redworlds/jobs/opening_world.py), on pymrio's test world."""

import json
from pathlib import Path
from typing import Any

import pandas as pd
import pymrio
import pytest

from redworlds.config import load_config
from redworlds.engine.io_tables import CO2_STRESSOR, GHG_EXTENSION, GHG_STRESSOR, HOUSEHOLDS
from redworlds.jobs.hindcast_sectors import CHECK_YEAR, observed_co2_by_group
from redworlds.jobs.opening_world import (
    HOME_FUEL,
    ROAD_FUEL,
    check_same_walk,
    household_fuel_co2_t,
    household_fuel_tj,
    load_walked_world,
    read_stamp,
    real_world_factors,
    record_in_world,
    solve_years,
)
from redworlds.jobs.prepare_sector_co2 import load_sector_co2
from redworlds.jobs.sector_groups import ROAD_PART
from redworlds.jobs.walk_baseline import SAVED_YEARS, load_walk_base

REGION = "reg1"
HOME = (REGION, HOUSEHOLDS)
FUEL = "mining"


def _world(test_mrio: pymrio.IOSystem, road_gg: float, home_gg: float, other_gases_kg: float) -> pymrio.IOSystem:
    """The test world with households' own CO2 split into road and home fuel, and an energy account of 1 TJ a euro."""
    world = test_mrio.copy()
    assert world.Y is not None and world.x is not None
    columns, cells = world.Y.columns, world.x.index
    own = {
        "impacts": pd.DataFrame(0.0, index=pd.Index([CO2_STRESSOR, GHG_STRESSOR]), columns=columns),
        ROAD_PART[0]: pd.DataFrame(0.0, index=pd.Index([ROAD_PART[1]]), columns=columns),
    }
    own["impacts"].loc[CO2_STRESSOR, HOME] = road_gg + home_gg
    own["impacts"].loc[GHG_STRESSOR, HOME] = (road_gg + home_gg) * 1e6 + other_gases_kg
    own[ROAD_PART[0]].loc[ROAD_PART[1], HOME] = road_gg
    units = {"impacts": ["Gg", "kg CO2 eq."], ROAD_PART[0]: ["Gg"]}
    for name, emitted in own.items():
        unit = pd.DataFrame({"unit": units[name]}, index=emitted.index)
        made = pd.DataFrame(0.0, index=emitted.index, columns=cells)
        setattr(world, name, pymrio.Extension(name=name, F=made, F_Y=emitted, unit=unit))
    energy = world.x["indout"].to_frame("Energy Carrier Supply: Total").T
    world.satellite = pymrio.Extension(name="satellite", F=energy, unit=pd.DataFrame({"unit": ["TJ"]}, energy.index))
    return world


def _record(use: str | None, **more: Any) -> dict[str, Any]:
    record = {"key": "tape", "direct_emissions_share_co2": 0.5, "direct_emissions_share_co2e": 0.5, **more}
    return record if use is None else {**record, "fuel_use": use}


def test_a_tape_is_solved_at_the_opening_and_in_each_later_world() -> None:
    assert solve_years(2050) == (2050, 2060, 2100)
    assert solve_years(2040) == (2040, 2050, 2060, 2100)
    assert set(solve_years(2040)) <= set(SAVED_YEARS), "the walk must save every world a tape is solved in"


def test_a_missing_world_says_how_to_build_it(tmp_path: Path, test_mrio: pymrio.IOSystem) -> None:
    with pytest.raises(FileNotFoundError, match="just walk-baseline"):
        load_walked_world(2050, tmp_path, test_mrio, {})


def test_read_stamp_reads_the_walks_own_record(tmp_path: Path) -> None:
    (tmp_path / "walk.json").write_text(json.dumps({"year": 2050, "stamp": "abc", "steps": []}))
    assert read_stamp(tmp_path) == "abc"


def test_worlds_of_two_walks_are_refused() -> None:
    assert check_same_walk({"2050": "abc", "2100": "abc"}) == "abc"
    with pytest.raises(ValueError, match="different walks"):
        check_same_walk({"2050": "abc", "2100": "def"})


def test_worlds_older_than_the_input_tables_are_refused() -> None:
    assert check_same_walk({"2050": "abc"}, current="abc") == "abc"
    with pytest.raises(ValueError, match="input tables now give def"):
        check_same_walk({"2050": "abc"}, current="def")


def test_households_own_fuel_is_split_into_road_and_home(test_mrio: pymrio.IOSystem) -> None:
    world = _world(test_mrio, road_gg=30.0, home_gg=10.0, other_gases_kg=0.0)

    assert household_fuel_co2_t(world, REGION, ROAD_FUEL) == pytest.approx(30e3)
    assert household_fuel_co2_t(world, REGION, HOME_FUEL) == pytest.approx(10e3)
    with pytest.raises(ValueError, match="fuel use"):
        household_fuel_co2_t(world, REGION, "ships")


def test_household_fuel_energy_is_read_at_the_tables_prices(test_mrio: pymrio.IOSystem) -> None:
    world = _world(test_mrio, 1.0, 1.0, 0.0)
    assert world.Y is not None
    spent = float(world.Y.loc[(slice(None), FUEL), HOME].sum())
    assert household_fuel_tj(world, REGION, [FUEL]) == pytest.approx(spent)


def test_a_record_without_a_fuel_comes_back_as_it_was(test_mrio: pymrio.IOSystem) -> None:
    world = _world(test_mrio, 30.0, 10.0, 0.0)
    record = _record(None, service_energy_ratio=0.3)
    assert record_in_world(record, world, world, REGION, [FUEL]) == record


def test_a_record_is_unchanged_in_the_world_it_was_measured_on(test_mrio: pymrio.IOSystem) -> None:
    base = _world(test_mrio, 30.0, 10.0, 4e6)
    record = _record(ROAD_FUEL, service_energy_ratio=0.3)

    result = record_in_world(record, base, base, REGION, [FUEL])

    assert result["direct_emissions_share_co2"] == pytest.approx(0.5)
    assert result["direct_emissions_share_co2e"] == pytest.approx(0.5)
    assert result["service_energy_ratio"] == pytest.approx(0.3)


def test_a_fuel_tape_follows_the_fuel_still_burnt(test_mrio: pymrio.IOSystem) -> None:
    """Road CO2 falls to a third and home CO2 stays: the road tape's share and its electricity both fall.

    In the base the tape's fuel is half of 40 Gg, 20 Gg. A third of that is 6.67 Gg, of 20 Gg now. Fuel
    purchases have not moved, so only a third of what the tape removes needs replacing.
    """
    base = _world(test_mrio, road_gg=30.0, home_gg=10.0, other_gases_kg=4e6)
    world = _world(test_mrio, road_gg=10.0, home_gg=10.0, other_gases_kg=4e6)

    result = record_in_world(_record(ROAD_FUEL, service_energy_ratio=0.3), world, base, REGION, [FUEL])

    assert result["direct_emissions_share_co2"] == pytest.approx((20.0 / 3.0) / 20.0)
    assert result["direct_emissions_share_co2e"] == pytest.approx((20.0 / 3.0 + 2.0) / 24.0)
    assert result["service_energy_ratio"] == pytest.approx(0.1)


def test_a_home_fuel_tape_is_not_moved_by_electric_cars(test_mrio: pymrio.IOSystem) -> None:
    """The home fuel is the same 20 Gg; it is a larger share of a smaller total. One share serves both rows."""
    base = _world(test_mrio, road_gg=20.0, home_gg=20.0, other_gases_kg=0.0)
    world = _world(test_mrio, road_gg=5.0, home_gg=20.0, other_gases_kg=0.0)
    record = {"key": "tape", "fuel_use": HOME_FUEL, "direct_emissions_share": 0.25}

    result = record_in_world(record, world, base, REGION, [FUEL])

    assert result["direct_emissions_share_co2"] == pytest.approx(10.0 / 25.0)
    assert result["direct_emissions_share_co2e"] == pytest.approx(10.0 / 25.0)
    assert "service_energy_ratio" not in result


def test_real_world_factors_are_the_record_over_the_walk() -> None:
    """A walk at half the record's CO2 everywhere gives a factor of two for the world and each region."""
    record = load_sector_co2()
    observed = observed_co2_by_group(record, (CHECK_YEAR,))[CHECK_YEAR].dropna()
    walked = (observed / 2.0).rename("co2_gt").reset_index().assign(run="walk", year=CHECK_YEAR)

    factors = real_world_factors(walked, record, CHECK_YEAR)

    assert set(factors) == {"World", *observed.index.get_level_values("region")}
    assert all(factor == pytest.approx(2.0) for factor in factors.values())


@pytest.mark.integration
def test_a_saved_worlds_co2_equivalent_agrees_with_its_co2() -> None:
    """The rebuilt row holds all of the walked CO2 and more, in industries and in households."""
    worlds_path = Path(load_config()["data"]["worlds_path"])
    try:
        walked = load_walked_world(2050, worlds_path, load_walk_base(worlds_path))
    except FileNotFoundError as missing:
        pytest.skip(str(missing))

    account = getattr(walked.world, GHG_EXTENSION)
    for name in ("F", "F_Y"):
        table = getattr(account, name)
        assert (table.loc[GHG_STRESSOR] - table.loc[CO2_STRESSOR] * 1e6 >= -1.0).all()
