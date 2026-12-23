"""Tests for the aviation and shipping step: the record shared out, then travel, freight and fuel."""

import pandas as pd
import pymrio
import pytest

from redworlds.engine.io_tables import CO2_STRESSOR, GHG_EXTENSION, recalculate_from_final_demand
from redworlds.jobs.aviation_shipping import (
    AviationShippingPath,
    apply_aviation_shipping,
    aviation_shipping_path,
    freight,
    fuel_for_the_same,
    load_aviation_shipping_ledger,
    travel,
    with_international,
)
from redworlds.jobs.prepare_materials import INCOME, POPULATION
from redworlds.jobs.prepare_sector_co2 import AVIATION, SHIPPING, load_sector_co2
from redworlds.jobs.sector_groups import group_co2_gt, model_co2_by_group

LEDGER = pd.DataFrame(
    [
        ("World", 2024, "aviation_need_half_income", 20000.0),
        ("World", 2024, "aviation_need_steepness", 2.0),
        ("World", 2024, "shipping_gdp_elasticity", 1.0),
        ("World", 2023, "aviation_fuel_rate", -0.01),
        ("World", 2050, "aviation_fuel_rate", -0.005),
        ("World", 2023, "shipping_fuel_rate", -0.02),
        ("World", 2050, "shipping_fuel_rate", -0.01),
        ("North", 2011, "international_aviation_share", 0.75),
        ("South", 2011, "international_aviation_share", 0.25),
        ("North", 2011, "international_shipping_share", 0.5),
        ("South", 2011, "international_shipping_share", 0.5),
    ],
    columns=["region", "year", "variable", "value"],
)
YEARS = pd.Index(range(2023, 2101))


def _drivers(income: float = 20000.0, growth: float = 0.0, people: float = 100.0) -> pd.DataFrame:
    return pd.DataFrame(
        {INCOME: [income * (1.0 + growth) ** (year - 2023) for year in YEARS], POPULATION: people}, index=YEARS
    )


def _record() -> pd.DataFrame:
    rows = [
        (region, group, year, mt)
        for year in (2011, 2022, 2023)
        for region, group, mt in (
            ("North", "Aviation", 40.0),
            ("South", "Aviation", 10.0),
            ("North", "Shipping", 5.0),
            ("South", "Shipping", 5.0),
            ("North", "Buildings", 70.0),
            ("World", "International aviation", 100.0),
            ("World", "International shipping", 200.0),
        )
    ]
    return pd.DataFrame(rows, columns=["region", "sector_group", "year", "co2_mt"])


def test_international_trips_are_shared_out_and_nothing_is_lost() -> None:
    shared = with_international(_record(), LEDGER)

    of_2023 = shared[shared["year"] == 2023].set_index(["region", "sector_group"])["co2_mt"]
    assert of_2023[("North", "Aviation")] == pytest.approx(40.0 + 75.0)
    assert of_2023[("South", "Shipping")] == pytest.approx(5.0 + 100.0)
    assert of_2023[("North", "Buildings")] == pytest.approx(70.0)
    assert "World" not in set(shared["region"])
    assert shared["co2_mt"].sum() == pytest.approx(_record()["co2_mt"].sum())


def test_shares_that_do_not_sum_to_one_are_refused() -> None:
    with pytest.raises(ValueError, match="must sum to one"):
        with_international(_record(), LEDGER[LEDGER["region"] != "South"])


def test_travel_rises_with_income_more_where_people_are_poor() -> None:
    poor = travel(LEDGER, _drivers(5000.0, 0.03))
    rich = travel(LEDGER, _drivers(50000.0, 0.03))

    assert poor[2023] == rich[2023] == pytest.approx(1.0)
    assert poor[2050] > 2.0 * rich[2050]
    assert rich[2050] > 1.0


def test_freight_follows_the_whole_worlds_economy() -> None:
    """One region doubles its people and the other stays: with equal economies, half as much again."""
    growing = _drivers()
    growing.loc[2050:, POPULATION] = 200.0

    shipped = freight(LEDGER, {"North": growing, "South": _drivers()})

    assert shipped[2049] == pytest.approx(1.0)
    assert shipped[2050] == pytest.approx(1.5)


def test_fuel_falls_at_one_rate_to_2050_and_another_after() -> None:
    fuel = fuel_for_the_same(LEDGER, "aviation_fuel_rate", YEARS)

    assert fuel[2023] == pytest.approx(1.0)
    assert fuel[2050] == pytest.approx(0.99**27)
    assert fuel[2060] == pytest.approx(0.99**27 * 0.995**10)


def test_the_path_is_the_record_then_the_rule() -> None:
    path = aviation_shipping_path(LEDGER, _record(), {"North": _drivers(), "South": _drivers()})

    assert path.aviation.loc[[2011, 2022, 2023], "North"].tolist() == pytest.approx([115.0] * 3)
    assert path.aviation.loc[2050, "North"] == pytest.approx(115.0 * 0.99**27)
    assert path.shipping.loc[2050, "South"] == pytest.approx(105.0 * 0.98**27)


def test_the_step_sets_aircraft_and_ships_and_nothing_else(test_mrio: pymrio.IOSystem) -> None:
    sectors = dict.fromkeys(test_mrio.get_sectors(), "Industry") | {"transport": "Aviation", "trade": "Shipping"}
    base = test_mrio.copy()
    co2 = pymrio.Extension(name=GHG_EXTENSION, unit=pd.DataFrame({"unit": ["Gg"]}, index=pd.Index([CO2_STRESSOR])))
    for name in ("F", "F_Y", "S", "S_Y"):
        setattr(co2, name, getattr(base.emissions, name).iloc[[0]].astype(float).set_axis(pd.Index([CO2_STRESSOR])))
    setattr(base, GHG_EXTENSION, co2)
    grown = base.copy()
    assert grown.Y is not None
    grown.Y = grown.Y * 1.5
    grown = recalculate_from_final_demand(grown)
    regions = list(base.get_regions())
    air = pd.DataFrame({region: [10.0, 12.0] for region in regions}, index=[2011, 2030])
    sea = pd.DataFrame({region: [10.0, 9.0] for region in regions}, index=[2011, 2030])

    result = apply_aviation_shipping(grown, base, AviationShippingPath(air, sea), 2030, sectors)

    for group, change in ((AVIATION, 1.2), (SHIPPING, 0.9)):
        wanted = change * group_co2_gt(base, group, sectors)
        assert group_co2_gt(result, group, sectors).to_numpy() == pytest.approx(wanted.to_numpy())
    before, after = model_co2_by_group(grown, sectors), model_co2_by_group(result, sectors)
    others = ~before.index.get_level_values("sector").isin([AVIATION, SHIPPING])
    assert after[others].to_numpy() == pytest.approx(before[others].to_numpy())


def test_the_committed_shares_give_every_region_a_part_of_both() -> None:
    """The world's aircraft and ships come to 0.95 and 1.02 Gt in 2023, every region holding some of each."""
    shared = with_international(load_sector_co2(), load_aviation_shipping_ledger())

    of_2023 = shared[shared["year"] == 2023].pivot(index="region", columns="sector_group", values="co2_mt")
    assert len(of_2023) == 7
    assert (of_2023[[AVIATION, SHIPPING]] > 0.0).all().all()
    assert of_2023[AVIATION].sum() == pytest.approx(947.0, abs=5.0)
    assert of_2023[SHIPPING].sum() == pytest.approx(1015.0, abs=5.0)
