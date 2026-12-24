"""Tests for the electricity mix after the record (src/redworlds/jobs/electricity_forward.py).

The arithmetic is tested on a two-region world written by hand; the committed ledger is then
checked for its shape and for the figures it restates. No EXIOBASE download is needed.
"""

import math
from dataclasses import replace
from pathlib import Path

import pandas as pd
import pytest

from redworlds.engine.electricity import logistic_share
from redworlds.jobs.electricity_demand import DataCentreRule
from redworlds.jobs.electricity_forward import (
    CASES,
    COAL,
    GAS,
    HYDRO,
    LEDGER_COLUMNS,
    NUCLEAR,
    OIL,
    SOLAR,
    WIND,
    CleanPace,
    ForwardRule,
    FusionRule,
    forward_capacity,
    forward_generation,
    forward_rule,
    fossil_fleet,
    fusion_twh,
    load_forward_ledger,
    load_fossil_capacity,
    nuclear_multiplier,
    nuclear_twh,
    record_pace,
    solar_wind_rate,
    solar_wind_share_of_room,
    steady_clean_twh,
    usable_share,
)
from redworlds.jobs.prepare_usable_solar_wind import load_usable_solar_wind
from redworlds.jobs.technology_recipes import WORLD, with_world

BIOMASS = "Electricity by biomass and waste"
CLASSES = dict.fromkeys((COAL, GAS, OIL), "fossil") | dict.fromkeys((NUCLEAR, HYDRO, SOLAR, WIND, BIOMASS), "clean")
NO_FUSION = FusionRule(first_year=2101, gw_2100=0.0, ceiling=0.025, capacity_factor=0.85)
RULE = ForwardRule(
    case="central",
    ceiling=1.0,
    rate=0.12,
    own_pace=0.0,
    own_pace_since=2015,
    battery_hours={2025: 0.0},
    battery_hours_per_gw=3.0,
    usable={WORLD: {0.0: 0.75}},
    nuclear_multipliers={2025: 1.0, 2035: 1.5, 2050: 2.0},
    nuclear_to_plants=0.5,
    clean_pace=CleanPace(early=2013, late=2023, halves_every=25.0),
    plant_life={COAL: 45, GAS: 35, OIL: 35},
    new_plant_since=2015,
    fusion=NO_FUSION,
    data_centres=DataCentreRule({2025: 0.0}, 2035, 0.03, 0.05, 0.07, {}),
)

START_2025 = {
    "North": {COAL: 40.0, GAS: 20.0, OIL: 0.0, NUCLEAR: 10.0, HYDRO: 10.0, SOLAR: 10.0, WIND: 5.0, BIOMASS: 5.0},
    "South": {COAL: 60.0, GAS: 0.0, OIL: 0.0, NUCLEAR: 0.0, HYDRO: 20.0, SOLAR: 15.0, WIND: 0.0, BIOMASS: 5.0},
}
# The record: North's hydro has grown by 0.2 TWh a year and South's bioenergy has shrunk by 0.1. All else is level.
YEARLY_CHANGE = {("North", HYDRO): 0.2, ("South", BIOMASS): -0.1}
GENERATION = pd.DataFrame(
    [
        {
            "region": region,
            "year": year,
            "variable": product,
            "value": twh + YEARLY_CHANGE.get((region, product), 0.0) * (year - 2025),
        }
        for region, mix in START_2025.items()
        for product, twh in mix.items()
        for year in range(2011, 2026)
    ]
)
YEARS = pd.Index(range(2025, 2101))
# North needs no more than today; South grows by 4 TWh a year to 2050 and is level after.
DEMAND = pd.DataFrame({"North": 100.0, "South": [100.0 + 4.0 * min(year - 2025, 25) for year in YEARS]}, index=YEARS)
# Coal: all of it built before 2000 in North; South's is built 2016 to 2025. Gas: North adds 5 GW after 2015.
CAPACITY = pd.DataFrame(
    [
        {"region": region, "year": year, "variable": product, "value": value}
        for year in range(2000, 2026)
        for region, product, value in (
            ("North", COAL, 10.0),
            ("North", GAS, 5.0 if year <= 2015 else 10.0),
            ("North", OIL, 0.0),
            ("South", COAL, float(max(year - 2015, 0))),
            ("South", GAS, 0.0),
            ("South", OIL, 0.0),
        )
    ]
)


def _forward(demand: pd.DataFrame = DEMAND, planned: pd.DataFrame | None = None) -> pd.DataFrame:
    return forward_generation(GENERATION, CLASSES, RULE, demand, CAPACITY, planned)


def _mix(forward: pd.DataFrame, region: str, year: int) -> pd.Series:
    return forward[(forward["region"] == region) & (forward["year"] == year)].set_index("variable")["value"]


def test_generation_meets_the_need_in_every_year_without_negatives() -> None:
    """One row per region, year after 2025 and source; the sources sum to the need."""
    forward = _forward()
    totals = forward.pivot_table(index="year", columns="region", values="value", aggfunc="sum")

    assert len(forward) == 2 * 75 * len(CLASSES)
    assert (forward["value"] >= 0.0).all()
    assert (totals - DEMAND.loc[2026:]).abs().max().max() < 1e-9


def test_clean_supply_follows_its_rules() -> None:
    """Solar and wind keep their split and near their ceiling; hydro goes on growing; bioenergy stays."""
    forward = _forward()
    north, south = _mix(forward, "North", 2050), _mix(forward, "South", 2100)

    assert north[SOLAR] / north[WIND] == pytest.approx(2.0)
    assert north[HYDRO] == pytest.approx(10.0 + 0.2 * 25.0 / math.log(2.0) * 0.5)
    assert north[BIOMASS] == pytest.approx(5.0)
    assert south[BIOMASS] == pytest.approx(5.0)
    assert solar_wind_share_of_room(south.to_dict()) == pytest.approx(0.75, abs=0.01)
    assert south[[COAL, GAS, OIL]].sum() > 0.0


def test_a_region_builds_halfway_between_its_own_pace_and_the_shared_one() -> None:
    """North's share follows an S-curve at 0.2 a year toward 0.75; half of that and half of 0.12 is 0.16."""
    shares = {year: logistic_share(0.05, 0.75, 0.2, year - 2015) for year in range(2015, 2026)}
    record = pd.DataFrame(
        [
            {"region": region, "year": year, "variable": product, "value": twh}
            for year, share in shares.items()
            for region, solar in (("North", share), ("South", 0.0))
            for product, twh in ((SOLAR, solar), (COAL, 1.0 - solar))
        ]
    )
    halfway = replace(RULE, own_pace=0.5)

    assert solar_wind_rate(halfway, record, "North") == pytest.approx(0.16)
    assert solar_wind_rate(RULE, record, "North") == RULE.rate
    assert solar_wind_rate(halfway, record, "South") == RULE.rate  # no solar or wind, so no pace of its own


def test_share_of_room_counts_solar_wind_and_fossil_only() -> None:
    """North has 15 TWh of solar and wind beside 60 of fossil; hydro and nuclear do not count."""
    assert solar_wind_share_of_room(START_2025["North"]) == pytest.approx(0.2)
    assert solar_wind_share_of_room({HYDRO: 10.0}) == 0.0


def test_added_need_is_met_by_fossil_plants_alone() -> None:
    """Hold the clean plan and add 10 TWh of need: fossil generation rises by 10 and nothing else moves."""
    more = DEMAND.copy()
    more.loc[2040, "South"] += 10.0
    change = _mix(_forward(more, planned=DEMAND), "South", 2040) - _mix(_forward(), "South", 2040)

    assert change[[COAL, GAS, OIL]].sum() == pytest.approx(10.0)
    assert change.drop([COAL, GAS, OIL]).abs().max() < 1e-9


def test_new_nuclear_goes_half_to_plants_and_half_to_need() -> None:
    """The world's 10 TWh doubles by 2050. North has the plants and South the growth, so each gets 5 more."""
    start = pd.Series({"North": 10.0, "South": 0.0})
    path = nuclear_twh(RULE, start, DEMAND)

    assert path.loc[2025].to_dict() == {"North": 10.0, "South": 0.0}
    assert path.loc[2050].to_dict() == pytest.approx({"North": 15.0, "South": 5.0})
    assert path.loc[2100].sum() == pytest.approx(20.0)
    by_need = nuclear_twh(replace(RULE, nuclear_to_plants=0.0), start, DEMAND)
    assert by_need.loc[2050].to_dict() == pytest.approx({"North": 10.0, "South": 10.0})


def test_a_world_with_no_nuclear_stays_without() -> None:
    """Twice nothing is nothing, and no share is divided by zero."""
    path = nuclear_twh(RULE, pd.Series({"North": 0.0, "South": 0.0}), DEMAND)

    assert (path == 0.0).all(axis=None)


def test_a_pace_is_read_between_two_averages_and_never_falls() -> None:
    """0.2 TWh a year where the source grew, none where it shrank; a record too short is refused."""
    hydro, biomass = (
        GENERATION[GENERATION["variable"] == product].pivot(index="year", columns="region", values="value")
        for product in (HYDRO, BIOMASS)
    )

    assert record_pace(hydro, RULE.clean_pace).to_dict() == pytest.approx({"North": 0.2, "South": 0.0})
    assert record_pace(biomass, RULE.clean_pace)["South"] == 0.0
    with pytest.raises(ValueError, match="does not cover"):
        record_pace(hydro.loc[2015:], RULE.clean_pace)


def test_a_steady_source_leaves_2025_and_slows() -> None:
    """The first year adds about the record's pace, and the 25 years to 2075 add half what the 25 to 2050 did."""
    path = steady_clean_twh(GENERATION, HYDRO, RULE.clean_pace, [2026, 2050, 2075])["North"]

    assert path[2026] - 10.0 == pytest.approx(0.2, rel=0.02)
    assert path[2075] - path[2050] == pytest.approx((path[2050] - 10.0) / 2.0)


def test_nuclear_multiplier_is_a_straight_line_then_level() -> None:
    """Between the ledger's years nuclear moves in a straight line; after the last it is level."""
    assert nuclear_multiplier(RULE, 2030) == pytest.approx(1.25)
    assert nuclear_multiplier(RULE, 2100) == pytest.approx(2.0)


def test_fusion_starts_small_and_stays_under_its_ceiling() -> None:
    """100 GW in 2100 from 2060 is 5 GW in 2075; a small world caps it."""
    rule = FusionRule(first_year=2060, gw_2100=100.0, ceiling=0.025, capacity_factor=0.85)
    demand = pd.Series(60000.0, index=YEARS)
    made = fusion_twh(rule, demand)

    assert made[2060] == 0.0
    assert made[2075] / (0.85 * 8.76) == pytest.approx(5.27, abs=0.01)
    assert made[2100] == pytest.approx(100.0 * 0.85 * 8.76)
    assert fusion_twh(rule, demand / 10.0)[2100] == pytest.approx(0.025 * 6000.0)


def test_fossil_fleet_keeps_young_plants_and_builds_what_was_being_built() -> None:
    """South's coal, built since 2015, stands in 2055; of North's older fleet 20/45 stands in 2050."""
    south, _ = fossil_fleet(RULE, CAPACITY[CAPACITY["region"] == "South"], START_2025["South"])
    north, new_north = fossil_fleet(RULE, CAPACITY[CAPACITY["region"] == "North"], START_2025["North"])

    assert south.loc[2055, COAL] == pytest.approx(60.0)
    assert south.loc[2075, COAL] == 0.0
    assert north.loc[2050, COAL] == pytest.approx(40.0 * 20.0 / 45.0)
    assert north.loc[2070, COAL] == 0.0
    assert new_north == pytest.approx({COAL: 0.0, GAS: 1.0, OIL: 0.0})


def test_a_fossil_product_without_a_plant_life_is_refused() -> None:
    """A new fossil product must be given a life before it is walked."""
    with pytest.raises(ValueError, match="no plant life"):
        forward_generation(GENERATION, CLASSES | {"Electricity by peat": "fossil"}, RULE, DEMAND, CAPACITY)


def test_forward_capacity_keeps_the_2025_capacity_factor() -> None:
    """Capacity is generation over the region's 2025 output per GW."""
    capacity = with_world(
        pd.DataFrame(
            [
                {"region": "North", "year": 2025, "variable": SOLAR, "value": 10.0 / 8.76 / 0.2},
                {"region": "North", "year": 2025, "variable": WIND, "value": 5.0 / 8.76 / 0.3},
            ]
        )
    )
    forward = _forward()
    north = forward[forward["region"] == "North"]

    capacity_ahead = forward_capacity(GENERATION[GENERATION["region"] == "North"], north, capacity)
    solar_2050 = capacity_ahead[(capacity_ahead["year"] == 2050) & (capacity_ahead["variable"] == SOLAR)]
    generated = north[(north["year"] == 2050) & (north["variable"] == SOLAR)]["value"].iloc[0]

    assert float(solar_2050["value"].iloc[0]) == pytest.approx(generated / 8.76 / 0.2)
    assert WORLD not in set(capacity_ahead["region"])


def test_committed_ledger_has_its_shape_and_its_cases() -> None:
    """The committed ledger has the agreed columns, three cases, and the stated figures."""
    ledger = load_forward_ledger()

    assert list(ledger.columns) == LEDGER_COLUMNS
    assert set(ledger["status"]) <= {"ready", "provisional", "placeholder"}
    assert set(ledger["tier"]) <= {"committed", "read off"}
    assert set(ledger["kind"]) <= {"background", "named assumption"}
    assert ledger[["source", "licence"]].notna().all().all()
    rules = [forward_rule(ledger, case, data_centres=case, fusion=case) for case in CASES]
    assert [rule.ceiling for rule in rules] == [0.60, 1.0, 1.0]
    assert [rule.battery_hours[2100 if case != "low" else 2035] for case, rule in zip(CASES, rules, strict=True)] == [
        0.9,
        4.0,
        12.0,
    ]
    assert [rule.data_centres.ceiling for rule in rules] == [0.025, 0.07, 0.12]
    assert [rule.fusion.gw_2100 for rule in rules] == [0.0, 100.0, 350.0]
    central = forward_rule(ledger)
    assert central.rate == pytest.approx(0.12)
    assert central.nuclear_multipliers == {2025: 1.0, 2035: 1.48, 2050: 2.0}
    assert [rule.own_pace for rule in rules] == [0.0, 0.5, 0.5]
    assert central.nuclear_to_plants == 0.5
    assert central.clean_pace == CleanPace(early=2013, late=2023, halves_every=25.0)
    assert central.plant_life == {COAL: 45, GAS: 35, OIL: 35}


def test_committed_fossil_capacity_covers_every_region_and_year() -> None:
    """Seven regions, three fuels, 2000 to 2025, nothing negative."""
    capacity = load_fossil_capacity()

    assert len(capacity) == 7 * 3 * 26
    assert set(capacity["variable"]) == {COAL, GAS, OIL}
    assert (capacity["value"] >= 0.0).all()


def test_forward_rule_rejects_an_unknown_case() -> None:
    """Only the three cases exist."""
    with pytest.raises(ValueError, match="unknown case"):
        forward_rule(load_forward_ledger(), "extreme")


def test_the_ceiling_follows_the_hours_of_battery_and_the_region() -> None:
    """Straight lines between years and between hours; the world stands in for a region not named; building caps it."""
    usable = {WORLD: {0.0: 0.6, 4.0: 0.8}, "North": {0.0: 0.5, 4.0: 0.9}}
    rule = replace(RULE, battery_hours={2025: 0.0, 2035: 2.0, 2100: 4.0}, usable=usable)

    assert usable_share(rule, "North", 2025) == pytest.approx(0.5)
    assert usable_share(rule, "North", 2030) == pytest.approx(0.6)  # one hour: a quarter of the way up
    assert usable_share(rule, "South", 2035) == pytest.approx(0.7)
    assert usable_share(rule, "South", 2100) == pytest.approx(0.8)
    assert usable_share(replace(rule, ceiling=0.65), "South", 2100) == pytest.approx(0.65)


def test_a_table_of_one_figure_gives_the_constant_ceiling_exactly() -> None:
    """The socket changes nothing by itself: 0.75 in every region and year is the old rule, to the last digit."""
    flat = {level: 0.75 for level in (0.0, 2.0, 24.0)}
    storage = replace(
        RULE, battery_hours={2025: 0.3, 2050: 1.8, 2100: 4.0}, usable={r: flat for r in (WORLD, "North", "South")}
    )
    constant = replace(RULE, ceiling=0.75, usable={WORLD: {0.0: 1.0}})

    expected, found = (forward_generation(GENERATION, CLASSES, rule, DEMAND, CAPACITY) for rule in (constant, storage))

    pd.testing.assert_frame_equal(found, expected, check_exact=True)


def test_the_committed_storage_path_reads_as_the_plan_says() -> None:
    """On the world's average: about 72% in 2035, 75% in 2050 and 79% in 2100."""
    rule = forward_rule(load_forward_ledger(), usable=load_usable_solar_wind(fetched=Path("not there")))

    assert [round(usable_share(rule, WORLD, year), 2) for year in (2035, 2050, 2100)] == [0.72, 0.74, 0.79]
