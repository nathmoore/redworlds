"""The aviation and shipping step of the baseline walk: how much is flown and shipped, and the fuel it takes.

To 2023 aircraft and ships change as the record did (``data/baseline/sector_co2.csv``). The record gives
domestic trips by region and international ones for the world only, so those are shared out
between regions (:func:`with_international`) by a fixed share each. After 2023, three questions, each a
function that can be replaced on its own:

1. **How much is flown** (:func:`travel`): it rises with a region's income and levels off. Each region keeps
   its own level, which its size and habits set. Fitted on countries' domestic flights by
   ``jobs/fit_aviation_shipping.py``.
2. **How much is shipped** (:func:`freight`): it follows the world's economy, at one pace for every region's
   ships, since a ship serves whoever trades.
3. **How much fuel that takes** (:func:`fuel_for_the_same`): less each year at a stated rate, half of it after 2050.

No new fuels: none is in a frozen-policy path. It reaches the table as one factor per region on the CO2 of
air transport, and one on that of sea and inland water transport.

References:
  - docs/design/how_we_predict_the_future.md — "Aviation and shipping"
  - docs/plans/03-baseline-walk.md — task 17
"""

from collections.abc import Mapping
from dataclasses import dataclass

import pandas as pd
import pymrio

from redworlds.engine.emission_rates import cumulative_factor
from redworlds.engine.io_tables import recalculate_from_final_demand
from redworlds.engine.need import NeedCurve, need_path
from redworlds.jobs.electricity_demand import demand_drivers
from redworlds.jobs.prepare_electricity import BASELINE_DATA
from redworlds.jobs.prepare_materials import INCOME, POPULATION
from redworlds.jobs.prepare_sector_co2 import (
    AVIATION,
    INTERNATIONAL_AVIATION,
    INTERNATIONAL_SHIPPING,
    SHIPPING,
    WORLD,
    load_sector_co2,
    record_by_region,
)
from redworlds.jobs.road_transport import parameter
from redworlds.jobs.sector_groups import load_sector_concordance, set_group_co2

AVIATION_SHIPPING: str = "aviation_shipping"  # the step's name in the walk
AVIATION_SHIPPING_LEDGER = BASELINE_DATA / "aviation_shipping.csv"
AVIATION_SHIPPING_NEED = BASELINE_DATA / "aviation_shipping_need.csv"

BASE_YEAR: int = 2011
RECORD_LAST_YEAR: int = 2023

# The world-only rows of the record: the group each belongs to, and the ledger's row of regional shares.
INTERNATIONAL: dict[str, tuple[str, str]] = {
    INTERNATIONAL_AVIATION: (AVIATION, "international_aviation_share"),
    INTERNATIONAL_SHIPPING: (SHIPPING, "international_shipping_share"),
}


@dataclass(frozen=True)
class AviationShippingPath:
    """The step's answer: Mt of CO2 by year (down) and region (across), the record and then the rule."""

    aviation: pd.DataFrame
    shipping: pd.DataFrame


def load_aviation_shipping_ledger() -> pd.DataFrame:
    """Load the step's rows: those entered by hand and those fitted."""
    paths = (AVIATION_SHIPPING_LEDGER, AVIATION_SHIPPING_NEED)
    return pd.concat([pd.read_csv(path, comment="#") for path in paths], ignore_index=True)


def with_international(record: pd.DataFrame, ledger: pd.DataFrame) -> pd.DataFrame:
    """Return the sector record with international aviation and shipping shared out between regions.

    Args:
        record: ``region``, ``sector_group``, ``year`` and ``co2_mt``, the international groups under
            region ``World``.
        ledger: The step's rows, among them each region's share of each international group.

    Returns:
        The same columns, with no world-only rows: each region's aviation and shipping hold its
        share of the international.

    Raises:
        ValueError: If a group's shares do not sum to one.
    """
    parts = [record[~record["sector_group"].isin(INTERNATIONAL)]]
    for international, (group, variable) in INTERNATIONAL.items():
        world = record[(record["sector_group"] == international) & (record["region"] == WORLD)]
        shares = ledger[ledger["variable"] == variable].set_index("region")["value"].astype(float)
        if not world.empty and abs(shares.sum() - 1.0) > 1e-3:
            raise ValueError(f"{variable} must sum to one over the regions; got {shares.sum():.4f}")
        for region, share in shares.items():
            parts.append(world.assign(region=region, sector_group=group, co2_mt=world["co2_mt"] * share))
    joined = pd.concat(parts, ignore_index=True)
    return joined.groupby(["region", "sector_group", "year"], as_index=False)["co2_mt"].sum()


def travel(ledger: pd.DataFrame, drivers: pd.DataFrame) -> pd.Series:
    """Return how much a region flies by year, against the first year."""
    # A region keeps its own distance from the curve for good, so the curve's ceiling cancels out.
    curve = NeedCurve(1.0, parameter(ledger, "aviation_need_half_income"), parameter(ledger, "aviation_need_steepness"))
    flown = need_path(curve, drivers[INCOME], 1.0) * drivers[POPULATION]
    return flown / float(flown.iloc[0])


def freight(ledger: pd.DataFrame, drivers: Mapping[str, pd.DataFrame]) -> pd.Series:
    """Return how much the world ships by year, against the first year: its GDP to a fitted power."""
    gdp = pd.DataFrame({region: table[INCOME] * table[POPULATION] for region, table in drivers.items()}).sum(axis=1)
    return (gdp / float(gdp.iloc[0])) ** parameter(ledger, "shipping_gdp_elasticity")


def fuel_for_the_same(ledger: pd.DataFrame, variable: str, years: pd.Index) -> pd.Series:
    """Return the fuel the same travel or freight takes by year, against the first year."""
    rates = ledger[ledger["variable"] == variable]
    return pd.Series([cumulative_factor(rates, int(year)) for year in years], index=years)


def aviation_shipping_path(
    ledger: pd.DataFrame, record: pd.DataFrame, drivers: Mapping[str, pd.DataFrame]
) -> AviationShippingPath:
    """Return every region's aircraft and ships to the end of the walk.

    Args:
        ledger: The step's rows (:func:`load_aviation_shipping_ledger`).
        record: The sector record, the international groups for the world only.
        drivers: {region: income and population by year}, from the record's last year.
    """
    shared = with_international(record, ledger)
    air_record, sea_record = record_by_region(shared, AVIATION), record_by_region(shared, SHIPPING)
    shipped = freight(ledger, drivers)
    air_fuel = fuel_for_the_same(ledger, "aviation_fuel_rate", shipped.index)
    sea_fuel = fuel_for_the_same(ledger, "shipping_fuel_rate", shipped.index)
    air, sea = {}, {}
    for region, table in drivers.items():
        flown = float(air_record[region][RECORD_LAST_YEAR]) * travel(ledger, table) * air_fuel
        moved = float(sea_record[region][RECORD_LAST_YEAR]) * shipped * sea_fuel
        air[region] = pd.concat([air_record[region].loc[: RECORD_LAST_YEAR - 1], flown])
        sea[region] = pd.concat([sea_record[region].loc[: RECORD_LAST_YEAR - 1], moved])
    return AviationShippingPath(pd.DataFrame(air), pd.DataFrame(sea))


def load_aviation_shipping_path(history: pd.DataFrame, economy: pd.DataFrame) -> AviationShippingPath:
    """Work out the step's path from the committed tables and the walk's economy.

    Args:
        history: Income and population by region (``prepare_materials.load_material_history``).
        economy: The walk's GDP and population by region and year.
    """
    drivers = demand_drivers(history, economy, RECORD_LAST_YEAR)
    return aviation_shipping_path(load_aviation_shipping_ledger(), load_sector_co2(), drivers)


def apply_aviation_shipping(
    world: pymrio.IOSystem,
    base: pymrio.IOSystem,
    path: AviationShippingPath,
    year: int,
    product_sector: dict[str, str] | None = None,
) -> pymrio.IOSystem:
    """Set each region's aviation and shipping CO2 to its 2011 figure times the path's change since; re-solve.

    Args:
        world: A calculated world with the earlier steps applied. Not mutated.
        base: The calculated base-year table.
        path: The step's path.
        year: The year being built.
        product_sector: {EXIOBASE product: emitting sector}; the committed concordance if not given.
    """
    sectors = product_sector or load_sector_concordance()
    for group, co2 in ((AVIATION, path.aviation), (SHIPPING, path.shipping)):
        world = set_group_co2(world, base, group, co2.loc[year] / co2.loc[BASE_YEAR], sectors)
    return recalculate_from_final_demand(world)
