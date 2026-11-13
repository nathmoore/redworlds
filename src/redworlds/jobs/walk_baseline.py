"""The baseline walk: apply the built steps in order and return the world of a given year.

This is the one place that knows the order of the steps and how each is fed. The hindcast
calls it for the years that have happened; the forward walk will call it for the years
that have not, with inputs that are assumptions in place of observations.

The steps, in the order they are named in ``STEPS``:

1. ``economy_size`` — each region's final demand scaled by its real GDP growth.
2. ``spending_mix`` — each household basket moved by growth in income per head.
3. ``electricity_mix`` — each region's generation moved, source by source, by the observed
   change since the base year; wind and solar follow recipes from outside the table.
4. ``electricity_use`` — electricity bought per unit of output set so that each region's
   generation has changed as observed.

A call may name any subset, which is how the hindcast shows what each step adds and how a
leave-one-out test is run. Whatever is named is always applied in the order above.

Every snapshot is built from the base-year table, not from the snapshot before it. The
steps built so far each read a level for the target year (GDP, generation by source), so
nothing is gained by chaining, and a year can be rebuilt on its own.

Run with ``just walk-baseline`` to build and cache the checkpoint years.

References:
  - docs/design/baseline_walk.md — the design, and "How the walk is built to be re-run"
  - docs/design/how_we_predict_the_future.md — what each step reads and assumes
"""

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

import pandas as pd
import pymrio

from redworlds.config import load_config
from redworlds.engine.economy import scale_economies
from redworlds.engine.electricity import electricity_supply_twh, electricity_use_factor, scale_electricity_use
from redworlds.engine.io_tables import recalculate_from_final_demand, recalculate_from_technical_coefficients
from redworlds.engine.spending import shift_spending_mix
from redworlds.jobs.build_baseline import BASELINE_NAME, TABLE_FORMAT
from redworlds.jobs.hindcast_electricity import generation_twh, load_generation_targets, shift_all_regions
from redworlds.jobs.prepare_economy import growth_factors
from redworlds.jobs.prepare_electricity import BASELINE_DATA, load_source_concordance
from redworlds.jobs.prepare_spending import ELASTICITY_LEDGER, product_elasticities
from redworlds.jobs.technology_recipes import (
    CAPACITY,
    TECHNOLOGY_COSTS,
    build_recipes,
    load_capacity,
    load_technology_costs,
    with_world,
)

BASE_YEAR: int = 2011
CHECKPOINT_YEARS: tuple[int, ...] = (2015, 2019, 2025)

ECONOMY_SIZE: str = "economy_size"
SPENDING_MIX: str = "spending_mix"
ELECTRICITY_MIX: str = "electricity_mix"
ELECTRICITY_USE: str = "electricity_use"
STEPS: tuple[str, ...] = (ECONOMY_SIZE, SPENDING_MIX, ELECTRICITY_MIX, ELECTRICITY_USE)

ECONOMY_LEDGER = BASELINE_DATA / "economy.csv"
GENERATION_LEDGER = BASELINE_DATA / "electricity_generation.csv"
# The committed tables a walk reads. Their contents, with the steps applied, are what the
# version stamp is made from.
INPUT_FILES: tuple[Path, ...] = (ECONOMY_LEDGER, ELASTICITY_LEDGER, GENERATION_LEDGER, CAPACITY, TECHNOLOGY_COSTS)


@dataclass(frozen=True)
class WalkInputs:
    """Everything the built steps read, loaded once.

    Attributes:
        economy: Real GDP and population by region and year.
        elasticities: {region: {product: income elasticity}}.
        generation: Observed generation by region, year and electricity product.
        capacity: Installed wind and solar capacity, with world rows.
        technology_costs: The cost and performance ledger behind the recipes.
        technology_class: {electricity product: "clean" or "fossil"}.
    """

    economy: pd.DataFrame
    elasticities: dict[str, dict[str, float]]
    generation: pd.DataFrame
    capacity: pd.DataFrame
    technology_costs: pd.DataFrame
    technology_class: dict[str, str]


def load_walk_inputs() -> WalkInputs:
    """Load the committed driver tables from ``data/baseline/``."""
    return WalkInputs(
        economy=pd.read_csv(ECONOMY_LEDGER, comment="#"),
        elasticities=product_elasticities(),
        generation=load_generation_targets(),
        capacity=load_capacity(),
        technology_costs=load_technology_costs(),
        technology_class=load_source_concordance().set_index("exiobase_product")["technology_class"].to_dict(),
    )


def income_changes(economy: pd.DataFrame, year: int, base_year: int = BASE_YEAR) -> dict[str, float]:
    """Return {region: relative change in real GDP per person} between two ledger years."""
    gdp = growth_factors(economy, year, base_year, "GDP")
    population = growth_factors(economy, year, base_year, "Population")
    return {region: gdp[region] / population[region] - 1.0 for region in gdp}


def shift_all_spending(
    mrio: pymrio.IOSystem,
    elasticities: dict[str, dict[str, float]],
    changes: dict[str, float],
) -> pymrio.IOSystem:
    """Apply the spending-mix step to every region that has both elasticities and an income change."""
    result = mrio
    for region, change in changes.items():
        if region in elasticities:
            result = shift_spending_mix(result, region, elasticities[region], change)
    return result


def region_generation_twh(mrio: pymrio.IOSystem, products: list[str]) -> dict[str, float]:
    """Return {region: TWh generated by the listed electricity products} in a calculated system."""
    return {region: sum(electricity_supply_twh(mrio, region, products).values()) for region in mrio.get_regions()}


def set_electricity_use(
    world: pymrio.IOSystem,
    base: pymrio.IOSystem,
    generation: pd.DataFrame,
    products: list[str],
    year: int,
    base_year: int = BASE_YEAR,
) -> tuple[pymrio.IOSystem, dict[str, float]]:
    """Scale each region's electricity use so its generation has changed as observed.

    Args:
        world: The calculated world of ``year`` with every other step applied.
        base: The calculated base-year table.
        generation: Observed generation by region, year and product.
        products: The electricity products the record covers.
        year: The target year.
        base_year: The table's year.

    Returns:
        The re-solved world, and {region: the factor applied to electricity bought}.
    """
    model = region_generation_twh(world, products)
    table = region_generation_twh(base, products)
    factors: dict[str, float] = {}
    scaled = world
    for region in world.get_regions():
        observed_base = sum(generation_twh(generation, region, base_year).values())
        observed_target = sum(generation_twh(generation, region, year).values())
        factors[region] = electricity_use_factor(model[region], table[region], observed_base, observed_target)
        scaled = scale_electricity_use(scaled, region, products, factors[region])
    return recalculate_from_technical_coefficients(scaled), factors


def walk_to(
    base: pymrio.IOSystem,
    year: int,
    inputs: WalkInputs,
    steps: tuple[str, ...] = STEPS,
    base_year: int = BASE_YEAR,
) -> pymrio.IOSystem:
    """Return the calculated world of ``year``, built from the base-year table.

    Args:
        base: The calculated base-year table. Not mutated.
        year: The year to build. Every input must have a row for it.
        inputs: The driver tables, from :func:`load_walk_inputs`.
        steps: Which steps to apply. Order in this tuple does not matter; they are applied
            in the order of ``STEPS``.
        base_year: The table's year.

    Raises:
        ValueError: If a step is named that does not exist.
    """
    unknown = sorted(set(steps) - set(STEPS))
    if unknown:
        raise ValueError(f"unknown steps {unknown}; the built steps are {list(STEPS)}")
    products = list(inputs.technology_class)
    world = base
    recipes_changed = False

    if ELECTRICITY_MIX in steps:
        regions = list(base.get_regions())
        recipes = build_recipes(inputs.technology_costs, inputs.capacity, with_world(inputs.generation), regions, year)
        world, _ = shift_all_regions(base, inputs.generation, inputs.technology_class, year, recipes, base_year)
        recipes_changed = True
    if ECONOMY_SIZE in steps:
        world = scale_economies(world, growth_factors(inputs.economy, year, base_year))
    if SPENDING_MIX in steps:
        world = shift_all_spending(world, inputs.elasticities, income_changes(inputs.economy, year, base_year))

    if recipes_changed:
        world = recalculate_from_technical_coefficients(world)
    elif world is not base:
        world = recalculate_from_final_demand(world)
    if ELECTRICITY_USE in steps:
        world, _ = set_electricity_use(world, base, inputs.generation, products, year, base_year)
    return world


def walk_stamp(steps: tuple[str, ...] = STEPS, files: tuple[Path, ...] = INPUT_FILES) -> str:
    """Return a short fingerprint of a walk: its steps and the contents of its input tables.

    Two worlds with the same stamp were built from the same assumptions. Change a ledger
    row or the list of steps and the stamp changes, so a cached snapshot or an exported
    tape table can say which baseline it belongs to.
    """
    digest = hashlib.sha256()
    digest.update(",".join(step for step in STEPS if step in steps).encode())
    for path in files:
        digest.update(path.name.encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()[:12]


def snapshot_name(year: int, regions: int) -> str:
    """Return the folder name of a cached snapshot, in the pattern of the base-year world."""
    return f"baseline_{year}_agg{regions}"


def save_snapshot(world: pymrio.IOSystem, year: int, worlds_path: Path, stamp: str, steps: tuple[str, ...]) -> Path:
    """Write a snapshot beside the base-year world, with a ``walk.json`` saying what built it."""
    destination = worlds_path / snapshot_name(year, len(world.get_regions()))
    destination.mkdir(parents=True, exist_ok=True)
    world.save_all(destination, table_format=TABLE_FORMAT)
    (destination / "walk.json").write_text(json.dumps({"year": year, "stamp": stamp, "steps": list(steps)}, indent=2))
    return destination


def main() -> None:
    """Build and cache the checkpoint years from the cached base-year world."""
    worlds_path = Path(load_config()["data"]["worlds_path"])
    base = pymrio.load_all(worlds_path / BASELINE_NAME)
    inputs = load_walk_inputs()
    stamp = walk_stamp()
    for year in CHECKPOINT_YEARS:
        destination = save_snapshot(walk_to(base, year, inputs), year, worlds_path, stamp, STEPS)
        print(f"{year}: saved to {destination} (walk {stamp})")


if __name__ == "__main__":
    main()
