"""Tests for the buildings step: fuel burnt in homes and services, and how it moves to electricity."""

import pandas as pd
import pymrio
import pytest

from redworlds.engine.io_tables import CO2_STRESSOR, GHG_EXTENSION, recalculate_from_final_demand
from redworlds.jobs.buildings import (
    BuildingsPath,
    apply_buildings,
    buildings_path,
    fuel_burnt,
    heating_electricity,
    load_buildings_ledger,
    off_fuel_share,
)
from redworlds.jobs.prepare_materials import INCOME, POPULATION
from redworlds.jobs.prepare_sector_co2 import BUILDINGS
from redworlds.jobs.sector_groups import (
    ROAD_CO2_GG_PER_TJ,
    ROAD_ENERGY_ROW,
    group_co2_gt,
    model_co2_by_group,
    road_co2_gt,
    split_road_co2,
)

SECTORS = dict.fromkeys(("construction", "trade", "other"), "Buildings and services") | {
    "food": "Agriculture",
    "mining": "Fuel supply",
    "manufactoring": "Industry",
    "electricity": "Power and heat",
    "transport": "Transport",
}
LEDGER = pd.DataFrame(
    [
        ("buildings_need_half_income", 8000.0),
        ("buildings_need_steepness", 1.0),
        ("buildings_fuel_yearly_fall", 0.01),
        ("heating_off_fuel_start_central", 2051),
        ("heating_off_fuel_speed_central", 0.1),
        ("heating_off_fuel_ceiling_central", 1.0),
        ("heating_kwh_per_kg_co2", 1.5),
    ],
    columns=["variable", "value"],
).assign(region="World")
YEARS = pd.Index(range(2023, 2101))


def _drivers(income: float = 20000.0, growth: float = 0.0) -> pd.DataFrame:
    return pd.DataFrame(
        {INCOME: [income * (1.0 + growth) ** (year - 2023) for year in YEARS], POPULATION: 100.0}, index=YEARS
    )


@pytest.fixture
def world(test_mrio: pymrio.IOSystem) -> pymrio.IOSystem:
    """The test world with EXIOBASE's CO2 row, a tenth of it road fuel, in an account of its own."""
    result = test_mrio.copy()
    source = result.emissions
    co2 = pymrio.Extension(name=GHG_EXTENSION, unit=pd.DataFrame({"unit": ["Gg"]}, index=pd.Index([CO2_STRESSOR])))
    fuel = pymrio.Extension(
        name=ROAD_ENERGY_ROW[0], unit=pd.DataFrame({"unit": ["TJ"]}, index=pd.Index([ROAD_ENERGY_ROW[1]]))
    )
    for name in ("F", "F_Y", "S", "S_Y"):
        row = getattr(source, name).iloc[[0]].astype(float)
        setattr(co2, name, row.set_axis(pd.Index([CO2_STRESSOR])))
        setattr(fuel, name, (row * 0.1 / ROAD_CO2_GG_PER_TJ).set_axis(pd.Index([ROAD_ENERGY_ROW[1]])))
    setattr(result, GHG_EXTENSION, co2)
    setattr(result, ROAD_ENERGY_ROW[0], fuel)
    return split_road_co2(result, SECTORS)


def test_with_income_and_people_unchanged_fuel_falls_by_the_yearly_rate() -> None:
    burnt = fuel_burnt(LEDGER, _drivers(), 500.0)

    assert burnt[2023] == pytest.approx(500.0)
    assert burnt[2050] == pytest.approx(500.0 * 0.99**27)


def test_fuel_rises_with_income_more_where_people_are_poor() -> None:
    """The same growth: from $2,000 a head it moves fuel far more than from $40,000."""
    flat = fuel_burnt(LEDGER, _drivers(), 100.0)[2050]
    poor = fuel_burnt(LEDGER, _drivers(2000.0, 0.03), 100.0)[2050] / flat
    rich = fuel_burnt(LEDGER, _drivers(40000.0, 0.03), 100.0)[2050] / flat

    assert poor > 1.5
    assert 1.0 < rich < 1.15


def test_no_heating_moves_off_fuel_before_its_start_and_a_share_of_the_rest_each_year_after() -> None:
    share = off_fuel_share(LEDGER, YEARS)

    assert (share.loc[:2050] == 0.0).all()
    assert share[2051] == pytest.approx(0.1)
    assert share[2052] == pytest.approx(0.19)
    assert share.max() < 1.0


def test_heating_moved_off_fuel_draws_electricity() -> None:
    """2 Mt at 1.5 kWh a kg is 3 TWh."""
    assert heating_electricity(LEDGER, pd.Series([2.0]))[0] == pytest.approx(3.0)


def test_the_path_is_the_record_then_the_rule_and_its_electricity_starts_at_nothing() -> None:
    record = pd.DataFrame({"North": [100.0, 90.0, 80.0]}, index=[2011, 2022, 2023])

    path = buildings_path(LEDGER, record, {"North": _drivers()})

    assert path.co2["North"].loc[[2011, 2022, 2023]].tolist() == pytest.approx([100.0, 90.0, 80.0])
    still_fuel = 80.0 * 0.99**28
    assert path.co2.loc[2051, "North"] == pytest.approx(0.9 * still_fuel)
    assert path.electricity.index[0] == 2025
    assert (path.electricity.loc[:2050] == 0.0).all().all()
    assert path.electricity.loc[2051, "North"] == pytest.approx(0.1 * still_fuel * 1.5)


def test_the_step_sets_each_regions_buildings_co2_and_nothing_else(world: pymrio.IOSystem) -> None:
    """Buildings land on 2011's times the path's change, whatever output did; road fuel in them is left alone."""
    assert world.Y is not None
    grown = world.copy()
    grown.Y = world.Y * 1.5
    grown = recalculate_from_final_demand(grown)
    regions = list(world.get_regions())
    path = BuildingsPath(pd.DataFrame({region: [10.0, 8.0] for region in regions}, index=[2011, 2030]), pd.DataFrame())

    result = apply_buildings(grown, world, path, 2030, SECTORS)

    wanted = 0.8 * group_co2_gt(world, BUILDINGS, SECTORS)
    assert group_co2_gt(result, BUILDINGS, SECTORS).to_numpy() == pytest.approx(wanted.to_numpy())
    assert road_co2_gt(result).to_numpy() == pytest.approx(road_co2_gt(grown).to_numpy())
    before, after = model_co2_by_group(grown, SECTORS), model_co2_by_group(result, SECTORS)
    others = before.index.get_level_values("sector") != "Buildings"
    assert after[others].to_numpy() == pytest.approx(before[others].to_numpy())
    assert result.x is not None and grown.x is not None
    assert result.x.to_numpy() == pytest.approx(grown.x.to_numpy())


@pytest.mark.parametrize("case", ["low", "central", "high"])
def test_the_committed_ledger_gives_every_case_and_most_heating_still_burns_fuel_in_2100(case: str) -> None:
    share = off_fuel_share(load_buildings_ledger(), YEARS, case)

    assert share[2050] == 0.0
    assert 0.1 < share[2100] < 0.6
