"""The worlds a tape is solved in: the walked world of the year the game opens in, and of later years.

A tape is solved in the opening year's world, in 2060's and in 2100's, with straight lines between
(:func:`solve_years`). The walk (``jobs/walk_baseline.py``) saves all of them. Three things stand between a
saved world and a tape, and this module does them:

1. **The worlds must come from the same walk.** Each carries a stamp saying which steps and
   input tables built it (:func:`load_walked_world`, :func:`check_same_walk`).
2. **The CO2-equivalent row must agree with the CO2 row.** The walk moves CO2 rates only, so
   the other row is rebuilt on loading (``engine.emission_rates.rebuild_co2_equivalent``).
3. **A record's fuel must be the fuel still burnt.** Two of a tape record's figures were measured on
   the 2011 table: the share of households' own emissions that comes from its fuel, and the electricity that
   replaces a euro of it. By 2050 many cars are electric in the baseline already, and the walk moves what
   they emit and leaves what is spent on fuel as it was. :func:`record_in_world` restates both.

It also compares the walk with the record of 2023 (:func:`real_world_factors`), for a reader who wants to
bring a figure to the real world's level. Nothing here applies that comparison.

References:
  - docs/design/assumptions.md — "The tapes are solved on the walked world"
  - docs/design/red_carbon_contract.md §4.4 — the table the tapes are exported to
"""

import json
from collections.abc import Collection, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd
import pymrio

from redworlds.actions.swap import ENERGY_EXTENSION, ENERGY_STRESSOR, energy_bought
from redworlds.engine.emission_rates import rebuild_co2_equivalent
from redworlds.engine.io_tables import CO2_STRESSOR, GHG_EXTENSION, GHG_STRESSOR, HOUSEHOLDS, emissions_to_tonnes
from redworlds.engine.scoring import WINDOW_END
from redworlds.jobs.fuel_supply import fuel_needed_shares
from redworlds.jobs.scoreboard import past_table
from redworlds.jobs.sector_groups import ROAD_PART, load_product_groups
from redworlds.jobs.walk_baseline import snapshot_name

GAME_REGIONS: int = 7
# The years after the opening whose worlds a tape is solved in too. 2060 is there because the last coal
# power leaves Europe by then: a power station's effect falls quickly up to it and slowly after.
LATER_YEARS: tuple[int, ...] = (2050, 2060, 2100)
RUN_THE_WALK: str = "Run `just walk-baseline`."

# What a tape's fuel is burnt in. The walk moves the two apart: vehicles by its road step, homes by its buildings step.
ROAD_FUEL: str = "road"
HOME_FUEL: str = "home"
FUEL_USES: tuple[str, ...] = (ROAD_FUEL, HOME_FUEL)


@dataclass(frozen=True)
class WalkedWorld:
    """A saved world of the walk, ready for a tape.

    Attributes:
        year: The year it stands for.
        name: Its folder in the worlds directory.
        stamp: The fingerprint of the walk that built it.
        world: The calculated table, with its CO2-equivalent row rebuilt.
    """

    year: int
    name: str
    stamp: str
    world: pymrio.IOSystem


def solve_years(opening_year: int, end_year: int = WINDOW_END) -> tuple[int, ...]:
    """Return the years whose worlds a tape is solved in: the opening year, then each of ``LATER_YEARS`` after it."""
    return (opening_year, *(year for year in LATER_YEARS if opening_year < year <= end_year))


def read_stamp(folder: Path) -> str:
    """Return the stamp of a saved world, or say how to build the world if it is not there."""
    record = folder / "walk.json"
    if not record.exists():
        raise FileNotFoundError(f"no walked world at {folder}. {RUN_THE_WALK}")
    return str(json.loads(record.read_text())["stamp"])


def load_walked_world(
    year: int, worlds_path: Path, base: pymrio.IOSystem, product_groups: Mapping[str, str] | None = None
) -> WalkedWorld:
    """Load one saved world of the walk and bring its CO2-equivalent row into step with its CO2.

    Args:
        year: A year the walk saves (``walk_baseline.SAVED_YEARS``).
        worlds_path: The worlds directory.
        base: The calculated 2011 table the walk started from (``walk_baseline.load_walk_base``).
        product_groups: {product: group}; the committed concordance if not given.

    Raises:
        FileNotFoundError: If the world has not been built.
    """
    name = snapshot_name(year, GAME_REGIONS)
    stamp = read_stamp(worlds_path / name)
    walked = pymrio.load_all(worlds_path / name)
    needed = fuel_needed_shares(walked, base, product_groups or load_product_groups())
    return WalkedWorld(year, name, stamp, rebuild_co2_equivalent(walked, base, needed))


def check_same_walk(stamps: Mapping[str, str], current: str | None = None) -> str:
    """Return the one stamp every named file carries, or raise.

    Args:
        stamps: {file or folder: its stamp}.
        current: The stamp a walk would have now (``walk_baseline.walk_stamp``), to catch worlds older
            than the input tables. Left out, only agreement between the files is checked.
    """
    found = set(stamps.values())
    if len(found) != 1:
        raise ValueError(f"these come from different walks: {dict(stamps)}. {RUN_THE_WALK}")
    stamp = found.pop()
    if current is not None and stamp != current:
        raise ValueError(
            f"the saved worlds are of walk {stamp}, and the input tables now give {current}. {RUN_THE_WALK}"
        )
    return stamp


def household_fuel_co2_t(mrio: pymrio.IOSystem, region: str, use: str) -> float:
    """Return tonnes of CO2 from the fuel a region's households burn themselves, in vehicles or in homes."""
    if use not in FUEL_USES:
        raise ValueError(f"fuel use must be one of {FUEL_USES}; got {use!r}")
    column = (region, HOUSEHOLDS)
    road = float(getattr(mrio, ROAD_PART[0]).F_Y.loc[ROAD_PART[1], column])
    total = float(getattr(mrio, GHG_EXTENSION).F_Y.loc[CO2_STRESSOR, column])
    burnt = road if use == ROAD_FUEL else total - road
    return emissions_to_tonnes(mrio, burnt, GHG_EXTENSION, CO2_STRESSOR)


def household_fuel_tj(mrio: pymrio.IOSystem, region: str, products: Collection[str]) -> float:
    """Return the energy in the fuel products a region's households buy, in TJ, at the table's prices."""
    assert mrio.Y is not None
    spend = mrio.Y.loc[(slice(None), list(products)), (region, [HOUSEHOLDS])]
    return energy_bought(mrio, spend, ENERGY_EXTENSION, ENERGY_STRESSOR)


def record_in_world(
    record: Mapping[str, Any], world: pymrio.IOSystem, base: pymrio.IOSystem, region: str, products: Collection[str]
) -> dict[str, Any]:
    """Restate a fuel tape's 2011 figures for a walked world; any other record comes back as it was.

    A record that moves households' own emissions says what its fuel is burnt in (``fuel_use``: ``road`` or
    ``home``). Two figures are restated:

    - ``direct_emissions_share_co2`` and ``_co2e``, the share of households' own emissions its fuel is
      responsible for. The fuel's CO2 has moved as the walk moved that use. Its other gases have moved with
      household spending, as :func:`~redworlds.engine.emission_rates.rebuild_co2_equivalent` has them.
    - ``service_energy_ratio``, for a SWAP: the electricity bought for each unit of fuel removed. The walk leaves
      fuel purchases as they were and moves the fuel burnt, so part of what is bought is burnt by nobody.
      Only the part still burnt needs electricity in its place.

    Args:
        record: A tape record (``tape_records.load_tape_records``).
        world: A walked world with its CO2-equivalent row rebuilt.
        base: The calculated 2011 table, with road transport's CO2 in an account of its own.
        region: The region the tape acts on.
        products: The products of the tape's basket that carry energy.
    """
    use = record.get("fuel_use")
    if use is None:
        return dict(record)
    column = (region, HOUSEHOLDS)

    def own_emissions(mrio: pymrio.IOSystem, stressor: str) -> float:
        value = float(getattr(mrio, GHG_EXTENSION).F_Y.loc[stressor, column])
        return emissions_to_tonnes(mrio, value, GHG_EXTENSION, stressor)

    def spending(mrio: pymrio.IOSystem) -> float:
        assert mrio.Y is not None
        return float(mrio.Y[column].sum())

    both = record.get("direct_emissions_share", 0.0)
    fuel_co2_then = record.get("direct_emissions_share_co2", both) * own_emissions(base, CO2_STRESSOR)
    fuel_co2e_then = record.get("direct_emissions_share_co2e", both) * own_emissions(base, GHG_STRESSOR)
    burnt_change = household_fuel_co2_t(world, region, use) / household_fuel_co2_t(base, region, use)
    fuel_co2 = fuel_co2_then * burnt_change
    other_gases = (fuel_co2e_then - fuel_co2_then) * spending(world) / spending(base)
    restated = {
        **record,
        "direct_emissions_share_co2": fuel_co2 / own_emissions(world, CO2_STRESSOR),
        "direct_emissions_share_co2e": (fuel_co2 + other_gases) / own_emissions(world, GHG_STRESSOR),
    }
    if "service_energy_ratio" in record:
        bought_change = household_fuel_tj(world, region, products) / household_fuel_tj(base, region, products)
        restated["service_energy_ratio"] = record["service_energy_ratio"] * burnt_change / bought_change
    return restated


def real_world_factors(walk_sectors: pd.DataFrame, sector_record: pd.DataFrame, year: int) -> dict[str, float]:
    """Return {World and each region: recorded CO2 over walked CO2 in one year}, the scoreboard's own comparison.

    A factor of 1.05 means the real figure was 5% above the walk's. Multiply a walked figure by it to state it
    at the real world's level.
    """
    table = past_table(walk_sectors, sector_record, year)
    rows = table[table["level"].isin(["world", "region"])]
    return {str(row["name"]): float(row["record_gt"] / row["walk_gt"]) for _, row in rows.iterrows()}
