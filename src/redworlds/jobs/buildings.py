"""The buildings step of the baseline walk: fuel burnt in homes and services, and how it moves to electricity.

To 2023 each region's CO2 from its buildings changes as the record's did (``data/baseline/sector_co2.csv``).
After it, three questions, each a function that can be replaced on its own:

1. **How much fuel comfort takes** (:func:`fuel_burnt`): each region keeps its own level, which its climate
   sets. It rises with income where people are poor, soon levels off, and falls by a set share each
   year as buildings and boilers improve. Fitted by ``jobs/fit_buildings.py``.
2. **How much of it has moved off fuel** (:func:`off_fuel_share`): from 2051, boilers that wear out are
   replaced by electric heating at a stated rate. A named assumption, in three cases.
3. **What electricity that draws** (:func:`heating_electricity`), handed to the electricity steps as a part of
   the region's need (``jobs/electricity_demand.py``).

Heating that moved to electricity before 2051 is inside the fitted yearly fall, and its electricity
is inside the curve of electricity against income, so neither is added again. The same goes for cooling:
that curve was fitted on hot countries too.

It reaches the table as one factor per region on the CO2 of the fuel that services and
households burn, apart from their cars'. Purchases of fuel are not changed, so gas supply does not
follow (leans high). Left out: floor area, the mix of fuels, warmer winters.

References:
  - docs/design/how_we_predict_the_future.md — "Buildings"
  - docs/plans/03-baseline-walk.md — task 12
  - docs/plans/03-research.md — R13, R31
"""

from collections.abc import Mapping
from dataclasses import dataclass

import pandas as pd
import pymrio

from redworlds.engine.emission_rates import add_part, scale_emission_rates
from redworlds.engine.io_tables import recalculate_from_final_demand
from redworlds.engine.need import NeedCurve, need_path
from redworlds.jobs.electricity_demand import demand_drivers
from redworlds.jobs.electricity_forward import CENTRAL
from redworlds.jobs.prepare_electricity import BASELINE_DATA
from redworlds.jobs.prepare_materials import INCOME, POPULATION
from redworlds.jobs.prepare_sector_co2 import BUILDINGS, load_sector_co2, record_by_region
from redworlds.jobs.road_transport import parameter
from redworlds.jobs.sector_groups import (
    load_sector_concordance,
    model_co2_by_group,
    product_groups,
    road_part,
    without_road,
)

BUILDINGS_STEP: str = "buildings"  # the step's name in the walk
BUILDINGS_LEDGER = BASELINE_DATA / "buildings.csv"
BUILDINGS_NEED = BASELINE_DATA / "buildings_need.csv"
HEATING_ELECTRICITY: str = "heating"  # its part of the need for electricity

BASE_YEAR: int = 2011
RECORD_LAST_YEAR: int = 2023
ELECTRICITY_RECORD_LAST_YEAR: int = 2025


@dataclass(frozen=True)
class BuildingsPath:
    """The step's answer, each by year (down) and region (across).

    Attributes:
        co2: Mt from fuel burnt in buildings: the record, then the rule.
        electricity: TWh drawn by heating that has moved off fuel, from 2025.
    """

    co2: pd.DataFrame
    electricity: pd.DataFrame


def load_buildings_ledger() -> pd.DataFrame:
    """Load the step's rows: those entered by hand and those fitted."""
    return pd.concat([pd.read_csv(path, comment="#") for path in (BUILDINGS_LEDGER, BUILDINGS_NEED)], ignore_index=True)


def fuel_burnt(ledger: pd.DataFrame, drivers: pd.DataFrame, start_mt: float) -> pd.Series:
    """Return Mt of CO2 by year if no more heating moved off fuel than did in the past.

    Args:
        ledger: The step's rows.
        drivers: Income and population by year, from the record's last year.
        start_mt: That year's CO2.
    """
    # A region keeps its own distance from the curve for good, so the curve's ceiling cancels out.
    curve = NeedCurve(
        1.0, parameter(ledger, "buildings_need_half_income"), parameter(ledger, "buildings_need_steepness")
    )
    people = drivers[POPULATION]
    comfort = need_path(curve, drivers[INCOME], start_mt / float(people.iloc[0])) * people
    years_on = drivers.index.to_numpy(dtype=float) - float(drivers.index[0])
    return comfort * (1.0 - parameter(ledger, "buildings_fuel_yearly_fall")) ** years_on


def off_fuel_share(ledger: pd.DataFrame, years: pd.Index, case: str = CENTRAL) -> pd.Series:
    """Return the share of heating that has moved off fuel by each year: none before the start year.

    Each year the same share of what still burns fuel moves, up to the ceiling.
    """
    start, speed, ceiling = (
        parameter(ledger, f"heating_off_fuel_{dial}_{case}") for dial in ("start", "speed", "ceiling")
    )
    years_moving = (years.to_series() - (start - 1.0)).clip(lower=0.0)
    return ceiling * (1.0 - (1.0 - speed) ** years_moving)


def heating_electricity(ledger: pd.DataFrame, fuel_replaced_mt: pd.Series) -> pd.Series:
    """Return the TWh electric heating draws in place of fuel that would have given off so much CO2.

    A TWh per Mt is a kWh per kg.
    """
    return fuel_replaced_mt * parameter(ledger, "heating_kwh_per_kg_co2")


def buildings_path(
    ledger: pd.DataFrame, record: pd.DataFrame, drivers: Mapping[str, pd.DataFrame], case: str = CENTRAL
) -> BuildingsPath:
    """Return every region's buildings to the end of the walk.

    Args:
        ledger: The step's rows (:func:`load_buildings_ledger`).
        record: Buildings' CO2 in Mt by year (down) and region (across), 2011 to 2023.
        drivers: {region: income and population by year}, from the record's last year.
        case: The case of heating moving off fuel.
    """
    co2, electricity = {}, {}
    for region, table in drivers.items():
        burnt = fuel_burnt(ledger, table, float(record[region][RECORD_LAST_YEAR]))
        moved = burnt * off_fuel_share(ledger, burnt.index, case)
        co2[region] = pd.concat([record[region].loc[: RECORD_LAST_YEAR - 1], burnt - moved])
        electricity[region] = heating_electricity(ledger, moved).loc[ELECTRICITY_RECORD_LAST_YEAR:]
    return BuildingsPath(pd.DataFrame(co2), pd.DataFrame(electricity))


def load_buildings_path(history: pd.DataFrame, economy: pd.DataFrame, case: str = CENTRAL) -> BuildingsPath:
    """Work out the step's path from the committed tables and the walk's economy.

    Args:
        history: Income and population by region (``prepare_materials.load_material_history``).
        economy: The walk's GDP and population by region and year.
        case: The case of heating moving off fuel.
    """
    drivers = demand_drivers(history, economy, RECORD_LAST_YEAR)
    return buildings_path(load_buildings_ledger(), record_by_region(load_sector_co2(), BUILDINGS), drivers, case)


def buildings_co2_gt(mrio: pymrio.IOSystem, product_sector: dict[str, str]) -> pd.Series:
    """Return {region: CO2 in Gt of the fuel its services and households burn}, without their road fuel."""
    return model_co2_by_group(mrio, product_sector).xs(BUILDINGS, level="sector")


def apply_buildings(
    world: pymrio.IOSystem,
    base: pymrio.IOSystem,
    path: BuildingsPath,
    year: int,
    product_sector: dict[str, str] | None = None,
) -> pymrio.IOSystem:
    """Set each region's buildings CO2 to its 2011 figure in the table times the path's change since; re-solve.

    Args:
        world: A calculated world with the earlier steps applied. Not mutated. Where it carries
            the road account, road fuel is left as it is.
        base: The calculated base-year table, with the same account.
        path: The step's path.
        year: The year being built.
        product_sector: {EXIOBASE product: emitting sector}; the committed concordance if not given.
    """
    sectors = product_sector or load_sector_concordance()
    wanted = buildings_co2_gt(base, sectors) * path.co2.loc[year] / path.co2.loc[BASE_YEAR]
    factors = (wanted / buildings_co2_gt(world, sectors)).to_dict()
    in_group = [product for product, group in product_groups(sectors).items() if group == BUILDINGS]
    products = {(region, product): factor for region, factor in factors.items() for product in in_group}
    scaled = scale_emission_rates(without_road(world), products, factors)
    road = road_part(world)
    return recalculate_from_final_demand(scaled if road is None else add_part(scaled, road, 1.0))
