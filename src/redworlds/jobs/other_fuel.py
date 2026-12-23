"""The other-fuel step of the baseline walk: the fuel burnt outside power, cars, buildings, aircraft and ships.

Five uses of fuel, each set to the record's change to 2023 (``data/baseline/sector_co2.csv``) and then to a
rule that can be replaced on its own:

1. **Industry other than steel and cement** (:func:`industry_fuel`). It rises with a region's income while people
   are poor and levels off, and the same goods take less fuel each year. Fitted on countries'
   histories by ``jobs/fit_other_fuel.py``; the yearly fall halves after 2050.
2. **Heat plants, farms, railways and pipelines, and waste** (:func:`fuel_per_person`). Each region goes on
   burning what it does a head. On country histories nothing fancier does clearly better.

Steel and cement are made by tonnes (``jobs/materials.py``), and refineries and mines follow the fuel that is
burnt (``jobs/fuel_supply.py``).

It reaches the table as one factor per region on each use's CO2. Output and recipes do not move.

References:
  - docs/design/how_we_predict_the_future.md — "8. The rest of industry, and other fuel"
  - docs/plans/03-baseline-walk.md — tasks 18 and 19
"""

from collections.abc import Mapping

import pandas as pd
import pymrio

from redworlds.engine.io_tables import recalculate_from_final_demand
from redworlds.engine.need import NeedCurve, need_path
from redworlds.jobs.aviation_shipping import fuel_for_the_same
from redworlds.jobs.electricity_demand import demand_drivers
from redworlds.jobs.prepare_electricity import BASELINE_DATA
from redworlds.jobs.prepare_materials import CEMENT_PROCESS_CO2, INCOME, MINERALS_FUEL_CO2, POPULATION, STEEL_CO2
from redworlds.jobs.prepare_sector_co2 import (
    AGRICULTURE,
    HEAT_PLANTS,
    INDUSTRY_FUEL,
    INDUSTRY_PROCESSES,
    TRANSPORT,
    WASTE,
    load_sector_co2,
    record_by_region,
)
from redworlds.jobs.road_transport import parameter
from redworlds.jobs.sector_groups import INDUSTRY, TONNE_RATES, load_sector_concordance, set_products_co2

OTHER_FUEL: str = "other_fuel"  # the step's name in the walk
OTHER_FUEL_NEED = BASELINE_DATA / "other_fuel_need.csv"

BASE_YEAR: int = 2011
RECORD_LAST_YEAR: int = 2023
# A use of fuel under this many Mt in a region's record is too small to read a change from: it follows people.
SMALLEST_MT: float = 5.0

# The uses that follow the number of people, by the name they have in the record and in the concordance.
PER_PERSON: tuple[str, ...] = (HEAT_PLANTS, AGRICULTURE, TRANSPORT, WASTE)

# The step's answer: {use of fuel: Mt of CO2 by year (down) and region (across)}.
OtherFuelPath = dict[str, pd.DataFrame]


def load_other_fuel_ledger() -> pd.DataFrame:
    """Load the step's rows, written by ``jobs/fit_other_fuel.py``."""
    return pd.read_csv(OTHER_FUEL_NEED, comment="#")


def rest_of_industry(sector_co2: pd.DataFrame, history: pd.DataFrame) -> pd.DataFrame:
    """Return the record's industry CO2 less steel's and cement's, in Mt by year and region.

    What leaves with cement is its chemistry and the fuel of cement, glass, brick and lime together, the finest
    the record gives.
    """
    whole = record_by_region(sector_co2, INDUSTRY_FUEL) + record_by_region(sector_co2, INDUSTRY_PROCESSES)
    by_tonnes = history.set_index(["year", "region"])[[STEEL_CO2, CEMENT_PROCESS_CO2, MINERALS_FUEL_CO2]].sum(axis=1)
    return whole - by_tonnes.unstack().loc[whole.index, whole.columns]


def industry_fuel(ledger: pd.DataFrame, drivers: pd.DataFrame, start_mt: float) -> pd.Series:
    """Return Mt of CO2 by year from a region's industry other than steel and cement.

    Args:
        ledger: The step's rows.
        drivers: Income and population by year, from the record's last year.
        start_mt: That year's CO2.
    """
    # A region keeps its own distance from the curve for good, so the curve's ceiling cancels out.
    curve = NeedCurve(1.0, parameter(ledger, "industry_need_half_income"), parameter(ledger, "industry_need_steepness"))
    people = drivers[POPULATION]
    made = need_path(curve, drivers[INCOME], start_mt / float(people.iloc[0])) * people
    return made * fuel_for_the_same(ledger, "industry_fuel_rate", drivers.index)


def fuel_per_person(record: pd.Series, people: pd.Series) -> pd.Series:
    """Return Mt of CO2 by year: the record, then its last year's figure a head for everyone there is.

    Args:
        record: One region's CO2 by year, from the base year. A region whose record is close to nothing follows
            people from the start.
        people: Population by year, from the base year to the end of the walk.
    """
    last = BASE_YEAR if float(record.loc[BASE_YEAR]) < SMALLEST_MT else RECORD_LAST_YEAR
    start = max(float(record.loc[last]), 1e-3)  # a region with none in the record still needs a level to change from
    ahead = start * people.loc[last:] / float(people.loc[last])
    return pd.concat([record.loc[: last - 1], ahead])


def other_fuel_path(
    ledger: pd.DataFrame, sector_co2: pd.DataFrame, history: pd.DataFrame, drivers: Mapping[str, pd.DataFrame]
) -> OtherFuelPath:
    """Return every region's other fuel to the end of the walk.

    Args:
        ledger: The step's rows (:func:`load_other_fuel_ledger`).
        sector_co2: The sector record.
        history: Steel's and cement's CO2, and population, by region and year.
        drivers: {region: income and population by year}, from the record's last year.
    """
    industry = rest_of_industry(sector_co2, history)
    path = {
        INDUSTRY: pd.DataFrame(
            {
                region: pd.concat(
                    [
                        industry[region].loc[: RECORD_LAST_YEAR - 1],
                        industry_fuel(ledger, table, float(industry[region][RECORD_LAST_YEAR])),
                    ]
                )
                for region, table in drivers.items()
            }
        )
    }
    past = history.pivot(index="year", columns="region", values=POPULATION).loc[BASE_YEAR : RECORD_LAST_YEAR - 1]
    for use in PER_PERSON:
        record = record_by_region(sector_co2, use).fillna(0.0)
        path[use] = pd.DataFrame(
            {
                region: fuel_per_person(record[region], pd.concat([past[region], table[POPULATION]]))
                for region, table in drivers.items()
            }
        )
    return path


def load_other_fuel_path(history: pd.DataFrame, economy: pd.DataFrame) -> OtherFuelPath:
    """Work out the step's path from the committed tables and the walk's economy.

    Args:
        history: ``prepare_materials.load_material_history``.
        economy: The walk's GDP and population by region and year.
    """
    drivers = demand_drivers(history, economy, RECORD_LAST_YEAR)
    return other_fuel_path(load_other_fuel_ledger(), load_sector_co2(), history, drivers)


def apply_other_fuel(
    world: pymrio.IOSystem,
    base: pymrio.IOSystem,
    path: OtherFuelPath,
    year: int,
    product_sector: dict[str, str] | None = None,
) -> pymrio.IOSystem:
    """Set each region's CO2 from each use of fuel to its 2011 figure times the path's change since; re-solve.

    Args:
        world: A calculated world with the earlier steps applied. Not mutated.
        base: The calculated base-year table.
        path: The step's path.
        year: The year being built.
        product_sector: {EXIOBASE product: emitting sector}; the committed concordance if not given.
    """
    sectors = product_sector or load_sector_concordance()
    for use, co2 in path.items():
        products = [product for product, sector in sectors.items() if sector == use and product not in TONNE_RATES]
        world = set_products_co2(world, base, products, co2.loc[year] / co2.loc[BASE_YEAR])
    return recalculate_from_final_demand(world)
