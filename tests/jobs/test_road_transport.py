"""Tests for the road transport step (src/redworlds/jobs/road_transport.py) and its account in the table."""

import pandas as pd
import pymrio
import pytest

from redworlds.engine.io_tables import CO2_STRESSOR, GHG_EXTENSION, recalculate_from_final_demand
from redworlds.jobs.electricity_forward import CASES
from redworlds.jobs.prepare_materials import INCOME, POPULATION
from redworlds.jobs.prepare_sector_co2 import BUILDINGS, ROAD, load_sector_co2, record_by_region
from redworlds.jobs.road_transport import (
    RoadPath,
    SalesCurve,
    apply_road_transport,
    load_road_ledger,
    parameter,
    road_path,
    sales_curve,
)
from redworlds.jobs.sector_groups import (
    ROAD_CO2_GG_PER_TJ,
    ROAD_ENERGY_ROW,
    ROAD_PART,
    model_co2_by_group,
    road_co2_gt,
    split_road_co2,
)

POWER_PRODUCT = "electricity"
SECTORS = dict.fromkeys(("construction", "trade", "other"), "Buildings and services") | {
    "food": "Agriculture",
    "mining": "Fuel supply",
    "manufactoring": "Industry",
    POWER_PRODUCT: "Power and heat",
    "transport": "Transport",
}


@pytest.fixture
def world(test_mrio: pymrio.IOSystem) -> pymrio.IOSystem:
    """The test world with EXIOBASE's CO2 row, and road fuel that gives off a tenth of it in every cell."""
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
    return result


def _co2(mrio: pymrio.IOSystem, name: str = "F") -> pd.Series:
    return getattr(getattr(mrio, GHG_EXTENSION), name).loc[CO2_STRESSOR]


def test_road_co2_is_split_out_and_the_total_is_unchanged(world: pymrio.IOSystem) -> None:
    """A tenth of every cell but the power plants', whose vans stay with them."""
    split = split_road_co2(world, SECTORS)

    road = getattr(split, ROAD_PART[0]).F.loc[ROAD_PART[1]]
    assert road[("reg1", "transport")] == pytest.approx(0.1 * _co2(world)[("reg1", "transport")])
    assert road[("reg1", POWER_PRODUCT)] == 0.0
    assert _co2(split).equals(_co2(world))
    assert not hasattr(world, ROAD_PART[0])


def test_road_is_a_group_of_its_own_and_the_groups_still_sum_to_the_total(world: pymrio.IOSystem) -> None:
    plain = model_co2_by_group(world, SECTORS)
    split = model_co2_by_group(split_road_co2(world, SECTORS), SECTORS)

    assert ROAD not in plain.index.get_level_values("sector")
    assert split.sum() == pytest.approx(plain.sum())
    assert split[("reg1", BUILDINGS)] == pytest.approx(0.9 * plain[("reg1", BUILDINGS)])


def test_the_step_sets_each_regions_road_co2_and_nothing_else(world: pymrio.IOSystem) -> None:
    """Road CO2 lands on 2011's times the path's change, whatever the earlier steps did to output."""
    base = split_road_co2(world, SECTORS)
    grown = base.copy()
    assert grown.Y is not None
    grown.Y = grown.Y * 1.5
    grown = recalculate_from_final_demand(grown)
    regions = list(base.get_regions())
    co2 = pd.DataFrame({region: [10.0, 8.0] for region in regions}, index=[2011, 2030])
    path = RoadPath(co2, pd.DataFrame(), pd.DataFrame())

    result = apply_road_transport(grown, base, path, 2030)

    assert road_co2_gt(result).to_numpy() == pytest.approx((0.8 * road_co2_gt(base)).to_numpy())
    others = _co2(grown).sum() + _co2(grown, "F_Y").sum() - road_co2_gt(grown).sum() * 1e6
    after = _co2(result).sum() + _co2(result, "F_Y").sum() - road_co2_gt(result).sum() * 1e6
    assert after == pytest.approx(others)
    assert result.x is not None and grown.x is not None
    assert result.x.to_numpy() == pytest.approx(grown.x.to_numpy())


RECORD = pd.DataFrame({"USA and Canada": [100.0, 110.0], "South Asia": [20.0, 40.0]}, index=[2011, 2023])


def _drivers(growth: float) -> pd.DataFrame:
    years = range(2023, 2101)
    return pd.DataFrame(
        {INCOME: [10000.0 * (1.0 + growth) ** (year - 2023) for year in years], POPULATION: 100.0}, index=years
    )


DRIVERS = {"USA and Canada": _drivers(0.0), "South Asia": _drivers(0.02)}


def test_the_path_keeps_the_record_and_meets_it_where_the_rule_begins() -> None:
    path = road_path(load_road_ledger(), RECORD, DRIVERS)

    assert path.co2.loc[2011, "USA and Canada"] == 100.0
    assert path.co2.loc[2023].to_dict() == pytest.approx({"USA and Canada": 110.0, "South Asia": 40.0})


def test_electric_vehicles_cut_the_fuel_and_draw_power_instead() -> None:
    """The high case burns less fuel by 2050 than the central, and draws more; both draw nothing extra in 2025."""
    central, high = (road_path(load_road_ledger(), RECORD, DRIVERS, case) for case in ("central", "high"))

    assert (high.co2.loc[2050] < central.co2.loc[2050]).all()
    assert (high.electricity.loc[2050] > central.electricity.loc[2050]).all()
    assert (central.electricity.loc[2025] == 0.0).all()
    assert central.electricity.index[0] == 2025


def test_fuel_replaced_and_fuel_burnt_add_up_to_the_driving() -> None:
    """At the end of the century: electricity over kWh per kg, plus fuel, is what all-fuel driving would burn."""
    ledger = load_road_ledger()
    ratio = parameter(ledger, "ev_kwh_per_kg_co2")
    central, high = (road_path(ledger, RECORD, DRIVERS, case) for case in ("central", "high"))

    totals = [path.co2.loc[2100] + path.electricity.loc[2100] / ratio for path in (central, high)]

    assert totals[0].to_dict() == pytest.approx(totals[1].to_dict())


def test_a_region_takes_its_own_row_or_the_worlds() -> None:
    ledger = load_road_ledger()

    assert parameter(ledger, "car_life", "Mainland East Asia") == 13.0
    assert parameter(ledger, "car_life", "South Asia") == 20.0


def test_every_case_leaves_from_the_regions_own_share() -> None:
    for case in CASES:
        sales = sales_curve(load_road_ledger(), case)
        assert sales.share(0.1, 2023) == pytest.approx(0.1)
        assert sales.share(0.1, 2025) == pytest.approx(0.1)
        assert 0.1 < sales.share(0.1, 2100) <= sales.ceiling
    assert SalesCurve(0.06, 0.95).share(0.53, 2100) < 0.95


def test_a_region_with_a_published_share_for_2035_gets_there_and_the_others_take_the_worlds_pace() -> None:
    ledger = load_road_ledger()
    start = parameter(ledger, "ev_car_sales_share", "Mainland East Asia")

    assert sales_curve(ledger, region="Mainland East Asia").share(start, 2035) == pytest.approx(0.90)
    assert sales_curve(ledger, region="South Asia") == sales_curve(ledger)
    assert sales_curve(ledger, "high", "Mainland East Asia") == sales_curve(ledger, "high")
    # Trucks do not follow a region's cars: Europe has a figure for cars only.
    assert sales_curve(ledger, region="Europe and Central Asia", vehicle="truck") == sales_curve(ledger)


def test_the_committed_record_gives_every_region_its_road_co2() -> None:
    record = record_by_region(load_sector_co2(), ROAD)

    assert list(record.index) == list(range(2011, 2024))
    assert record.drop(columns="World", errors="ignore").shape[1] == 7
    assert record.notna().all().all()
