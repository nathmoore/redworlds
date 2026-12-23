"""The road transport step of the baseline walk: how much is driven, and how much of it on electricity.

To 2023 each region's road CO2 changes as the record's did (``data/baseline/sector_co2.csv``).
After it, four questions, each a function that can be replaced on its own:

1. **How much is driven** (:func:`driving`): fuel burnt per person rises with income and levels off
   (``engine/need.py``), as if every vehicle burnt fuel. Fitted by ``jobs/fit_road_transport.py``.
2. **How much fuel that takes**: a little less each year, fitted with the curve.
3. **How much of it is electric** (:func:`electric_share`): the electric share of sales follows an
   S-curve from each region's 2025, toward a published 2035 share where there is one, and the
   fleet follows as vehicles are replaced (``engine/fleet.py``). Cars and trucks
   are counted apart and then weighed together.
4. **What electricity it draws** (:func:`road_electricity`), handed to the electricity steps as a part of
   the region's need (``jobs/electricity_demand.py``).

It reaches the table as one factor per region on the CO2 of road fuel, wherever it is burnt:
households' cars and every industry's vans and trucks (``sector_groups.split_road_co2``). Purchases of fuel
are not changed, so refineries still make the fuel that is no longer burnt (leans high).

References:
  - docs/design/how_we_predict_the_future.md — "Road transport"
  - docs/plans/03-baseline-walk.md — task 11
  - docs/plans/03-research.md — R12
"""

from collections.abc import Mapping
from dataclasses import dataclass

import pandas as pd
import pymrio

from redworlds.engine.electricity import logistic_share, logistic_speed
from redworlds.engine.emission_rates import scale_part
from redworlds.engine.fleet import electric_share_of_fleet
from redworlds.engine.io_tables import recalculate_from_final_demand
from redworlds.engine.need import NeedCurve, need_path
from redworlds.jobs.electricity_demand import demand_drivers
from redworlds.jobs.electricity_forward import CENTRAL
from redworlds.jobs.prepare_electricity import BASELINE_DATA
from redworlds.jobs.prepare_materials import INCOME, POPULATION
from redworlds.jobs.prepare_sector_co2 import ROAD, load_sector_co2
from redworlds.jobs.sector_groups import ROAD_PART, road_co2_gt

ROAD_TRANSPORT: str = "road_transport"  # the step's name in the walk
ROAD_LEDGER = BASELINE_DATA / "road_transport.csv"
ROAD_NEED = BASELINE_DATA / "road_need.csv"
ROAD_ELECTRICITY: str = "road_transport"  # its part of the need for electricity

BASE_YEAR: int = 2011
RECORD_LAST_YEAR: int = 2023
ELECTRICITY_RECORD_LAST_YEAR: int = 2025
SALES_YEAR: int = 2025  # the year of the regional sales shares
OUTLOOK_YEAR: int = 2035  # the year of the published outlook some regions head for
ALL_REGIONS: str = "World"

CARS: str = "car"
TRUCKS: str = "truck"
VEHICLES: tuple[str, ...] = (CARS, TRUCKS)

KG_PER_MT: float = 1e9
PEOPLE_PER_MILLION: float = 1e6


@dataclass(frozen=True)
class SalesCurve:
    """The electric share of sales: an S-curve climbed from a region's own 2025."""

    speed: float
    ceiling: float

    def share(self, start: float, year: int) -> float:
        """Return the share in ``year``; before 2025 it is 2025's."""
        return logistic_share(start, self.ceiling, self.speed, max(year - SALES_YEAR, 0))


@dataclass(frozen=True)
class RoadPath:
    """The step's answer, each by year (down) and region (across).

    Attributes:
        co2: Mt from road fuel: the record, then the rule.
        electricity: TWh that electric vehicles draw beyond what they drew in 2025.
        electric_cars: The electric share of cars on the road.
    """

    co2: pd.DataFrame
    electricity: pd.DataFrame
    electric_cars: pd.DataFrame


def load_road_ledger() -> pd.DataFrame:
    """Load the step's rows: those entered by hand and those fitted."""
    return pd.concat([pd.read_csv(path, comment="#") for path in (ROAD_LEDGER, ROAD_NEED)], ignore_index=True)


def parameter(ledger: pd.DataFrame, variable: str, region: str = ALL_REGIONS) -> float:
    """Return one parameter: the region's row, or the world's where the region has none."""
    rows = ledger[ledger["variable"] == variable].set_index("region")["value"].astype(float)
    return float(rows[region] if region in rows.index else rows[ALL_REGIONS])


def outlook_share(ledger: pd.DataFrame, region: str, vehicle: str) -> float | None:
    """Return the electric share of sales the published outlook gives a region in 2035, or None."""
    rows = ledger[(ledger["variable"] == f"ev_{vehicle}_sales_share_{OUTLOOK_YEAR}") & (ledger["region"] == region)]
    return None if rows.empty else float(rows["value"].iloc[0])


def sales_curve(
    ledger: pd.DataFrame, case: str = CENTRAL, region: str = ALL_REGIONS, vehicle: str = CARS
) -> SalesCurve:
    """Return the named assumption for one case (low, central or high), region and kind of vehicle.

    In the central case, a region with a published share for 2035 climbs at the pace that gets
    it there from its 2025. Everyone else, and the other two cases, take the world's pace.
    """
    speed, ceiling = parameter(ledger, f"ev_sales_speed_{case}"), parameter(ledger, f"ev_sales_ceiling_{case}")
    heading_for = outlook_share(ledger, region, vehicle) if case == CENTRAL else None
    if heading_for is not None:
        start = parameter(ledger, f"ev_{vehicle}_sales_share", region)
        speed = logistic_speed(start, heading_for, ceiling, OUTLOOK_YEAR - SALES_YEAR)
    return SalesCurve(speed, ceiling)


def driving(ledger: pd.DataFrame, drivers: pd.DataFrame, start_mt: float) -> pd.Series:
    """Return how much a region drives by year, in Mt of CO2 as if every vehicle burnt fuel as in the first year.

    Args:
        ledger: The step's rows.
        drivers: Income and population (millions) by year, from the first year.
        start_mt: The first year's, with what electric vehicles saved put back.
    """
    curve = NeedCurve(
        ceiling=parameter(ledger, "road_need_ceiling"),
        half_income=parameter(ledger, "road_need_half_income"),
        steepness=parameter(ledger, "road_need_steepness"),
        gap_fade=parameter(ledger, "road_need_gap_fade"),
    )
    people = drivers[POPULATION] * PEOPLE_PER_MILLION
    per_head = need_path(curve, drivers[INCOME], start_mt * KG_PER_MT / float(people.iloc[0]))
    return per_head * people / KG_PER_MT


def electric_fleets(ledger: pd.DataFrame, driven: pd.Series, region: str, case: str = CENTRAL) -> pd.DataFrame:
    """Return the electric share of the fleet by year, for cars and for trucks.

    Each fleet grows as the driving does.
    """
    fleets = {}
    for vehicle in VEHICLES:
        start = parameter(ledger, f"ev_{vehicle}_sales_share", region)
        sales = sales_curve(ledger, case, region, vehicle)
        sold = pd.Series({year: sales.share(start, year) for year in driven.index})
        fleets[vehicle] = electric_share_of_fleet(
            driven,
            sold,
            parameter(ledger, f"{vehicle}_life", region),
            parameter(ledger, f"ev_{vehicle}_fleet_share", region),
        )
    return pd.DataFrame(fleets)


def electric_share(ledger: pd.DataFrame, fleets: pd.DataFrame) -> pd.Series:
    """Return the electric share of all driving, weighing cars and trucks by the fuel each burnt."""
    cars = parameter(ledger, "car_share_of_road_co2")
    return cars * fleets[CARS] + (1.0 - cars) * fleets[TRUCKS]


def road_electricity(ledger: pd.DataFrame, fuel_replaced_mt: pd.Series) -> pd.Series:
    """Return the TWh that electric vehicles draw in place of fuel that would have given off so much CO2.

    A TWh per Mt is a kWh per kg.
    """
    return fuel_replaced_mt * parameter(ledger, "ev_kwh_per_kg_co2")


def region_path(ledger: pd.DataFrame, record: pd.Series, drivers: pd.DataFrame, region: str, case: str = CENTRAL):
    """Return one region's (road CO2 in Mt, TWh drawn, electric share of cars), by year from the record's last."""
    # The fleets need only how driving grows, which does not depend on the level it starts from.
    growth = driving(ledger, drivers, float(record[RECORD_LAST_YEAR]))
    fleets = electric_fleets(ledger, growth, region, case)
    electric = electric_share(ledger, fleets)
    years_on = growth.index.to_numpy(dtype=float) - RECORD_LAST_YEAR
    less_fuel = (1.0 - parameter(ledger, "road_fuel_yearly_fall")) ** years_on
    if_all_fuel = growth / (1.0 - electric.iloc[0]) * less_fuel
    return if_all_fuel * (1.0 - electric), road_electricity(ledger, if_all_fuel * electric), fleets[CARS]


def road_path(
    ledger: pd.DataFrame, record: pd.DataFrame, drivers: Mapping[str, pd.DataFrame], case: str = CENTRAL
) -> RoadPath:
    """Return every region's road transport to the end of the walk.

    Args:
        ledger: The step's rows (:func:`load_road_ledger`).
        record: Road CO2 in Mt by year (down) and region (across), 2011 to 2023.
        drivers: {region: income and population by year}, from the record's last year.
        case: The case of the electric share of sales.
    """
    co2, electricity, cars = {}, {}, {}
    for region, table in drivers.items():
        burnt, drawn, cars[region] = region_path(ledger, record[region], table, region, case)
        co2[region] = pd.concat([record[region].loc[: RECORD_LAST_YEAR - 1], burnt])
        electricity[region] = (drawn - drawn[ELECTRICITY_RECORD_LAST_YEAR]).loc[ELECTRICITY_RECORD_LAST_YEAR:]
    return RoadPath(pd.DataFrame(co2), pd.DataFrame(electricity), pd.DataFrame(cars))


def road_record(sector_co2: pd.DataFrame) -> pd.DataFrame:
    """Return the record of road CO2 in Mt by year (down) and region (across)."""
    return sector_co2[sector_co2["sector_group"] == ROAD].pivot(index="year", columns="region", values="co2_mt")


def load_road_path(history: pd.DataFrame, economy: pd.DataFrame, case: str = CENTRAL) -> RoadPath:
    """Work out the step's path from the committed tables and the walk's economy.

    Args:
        history: Income and population by region (``prepare_materials.load_material_history``).
        economy: The walk's GDP and population by region and year.
        case: The case of the electric share of sales.
    """
    drivers = demand_drivers(history, economy, RECORD_LAST_YEAR)
    return road_path(load_road_ledger(), road_record(load_sector_co2()), drivers, case)


def apply_road_transport(world: pymrio.IOSystem, base: pymrio.IOSystem, path: RoadPath, year: int) -> pymrio.IOSystem:
    """Set each region's road CO2 to its 2011 figure in the table times the path's change since; re-solve.

    Args:
        world: A calculated world with the earlier steps applied, carrying the road account
            (``sector_groups.split_road_co2``). Not mutated.
        base: The calculated base-year table, with the same account.
        path: The step's path.
        year: The year being built.
    """
    wanted = road_co2_gt(base) * path.co2.loc[year] / path.co2.loc[BASE_YEAR]
    factors = (wanted / road_co2_gt(world)).to_dict()
    return recalculate_from_final_demand(scale_part(world, ROAD_PART, factors))
