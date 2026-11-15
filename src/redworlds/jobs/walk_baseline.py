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

**After 2025.** The two economy steps read GDP and population to 2100. The two electricity
steps have no forward rule yet and are *held*: a row of ``data/baseline/held_steps.csv``
says which past year each reads in place of the year being built. Held at 2025, the mix
step moves each source by its observed change from 2011 to 2025 (with the 2025 wind and
solar recipes), so each region keeps its 2025 mix while its demand follows the economy;
the use step applies the factor it found for 2025, so electricity bought per unit of
output stays at its 2025 level. A step with neither an input for the year nor a held row
is an error.

Run with ``just walk-baseline``. It builds 2015, 2019, 2025 and every fifth year from 2030
to 2100, twice: run ``walk`` on the default economy inputs (the OECD's GDP path when its
table has been fetched) and run ``walk_fallback_gdp`` on the committed fallback GDP, which
is what a fresh clone walks. World and regional CO2 for every year of both runs go to
``<worlds_path>/walk_co2.csv``, with ``walk_co2.json`` beside it naming each run's stamp
and GDP source. Full snapshots are saved only for 2015, 2019, 2025, 2050 and 2100 of run
``walk``: each is about 117 MB, and nothing yet reads the years between.

References:
  - docs/design/baseline_walk.md — the design, and "How the walk is built to be re-run"
  - docs/design/how_we_predict_the_future.md — what each step reads and assumes
"""

import hashlib
import json
from collections.abc import Collection, Mapping
from dataclasses import dataclass
from pathlib import Path

import pandas as pd
import pymrio

from redworlds.config import load_config
from redworlds.engine.economy import scale_economies
from redworlds.engine.electricity import electricity_supply_twh, electricity_use_factor, scale_electricity_use
from redworlds.engine.io_tables import (
    CO2_STRESSOR,
    GHG_EXTENSION,
    recalculate_from_final_demand,
    recalculate_from_technical_coefficients,
)
from redworlds.engine.spending import shift_spending_mix
from redworlds.jobs.build_baseline import BASELINE_NAME, TABLE_FORMAT
from redworlds.jobs.hindcast_electricity import generation_twh, load_generation_targets, shift_all_regions
from redworlds.jobs.prepare_economy import GDP_SOURCE_FETCHED, OECD_GDP_TABLE, gdp_source, growth_factors, load_economy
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
SNAPSHOT_YEARS: tuple[int, ...] = (*CHECKPOINT_YEARS, *range(2030, 2101, 5))
# Each full snapshot is about 117 MB; only these are written to disk.
SAVED_YEARS: tuple[int, ...] = (2015, 2019, 2025, 2050, 2100)

ECONOMY_SIZE: str = "economy_size"
SPENDING_MIX: str = "spending_mix"
ELECTRICITY_MIX: str = "electricity_mix"
ELECTRICITY_USE: str = "electricity_use"
STEPS: tuple[str, ...] = (ECONOMY_SIZE, SPENDING_MIX, ELECTRICITY_MIX, ELECTRICITY_USE)

ECONOMY_LEDGER = BASELINE_DATA / "economy.csv"
GENERATION_LEDGER = BASELINE_DATA / "electricity_generation.csv"
HELD_STEPS = BASELINE_DATA / "held_steps.csv"
# The committed tables a walk reads. Their contents, with the steps applied, are what the
# version stamp is made from; the fetched OECD GDP table is added when a run uses it.
INPUT_FILES: tuple[Path, ...] = (
    ECONOMY_LEDGER,
    ELASTICITY_LEDGER,
    GENERATION_LEDGER,
    CAPACITY,
    TECHNOLOGY_COSTS,
    HELD_STEPS,
)

HELD_AT_YEAR: str = "held_at_year"
ALL_REGIONS: str = "World"

GT_PER_GG: float = 1e-6
WORLD: str = "World"
CURVE_FILE: str = "walk_co2.csv"
RECORD_FILE: str = "walk_co2.json"
# {run name: force the committed fallback GDP}
RUNS: dict[str, bool] = {"walk": False, "walk_fallback_gdp": True}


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
        held: The held-step rows, from :func:`load_held_steps`.
    """

    economy: pd.DataFrame
    elasticities: dict[str, dict[str, float]]
    generation: pd.DataFrame
    capacity: pd.DataFrame
    technology_costs: pd.DataFrame
    technology_class: dict[str, str]
    held: pd.DataFrame


def load_held_steps(path: Path = HELD_STEPS) -> pd.DataFrame:
    """Load the rows that hold a step with no forward rule at a past year's value."""
    return pd.read_csv(path, comment="#")


def load_walk_inputs(force_fallback_gdp: bool = False) -> WalkInputs:
    """Load the driver tables; GDP after 2025 as ``load_economy`` chooses, or the fallback if forced."""
    return WalkInputs(
        economy=load_economy(force_fallback_gdp),
        elasticities=product_elasticities(),
        generation=load_generation_targets(),
        capacity=load_capacity(),
        technology_costs=load_technology_costs(),
        technology_class=load_source_concordance().set_index("exiobase_product")["technology_class"].to_dict(),
        held=load_held_steps(),
    )


def held_year(held: pd.DataFrame, step: str, year: int) -> int | None:
    """Return the past year whose inputs ``step`` reads when building ``year``, or None if not held.

    A row applies from its ``year`` on; where several apply, the latest wins.
    """
    rows = held[
        (held["step"] == step)
        & (held["region"] == ALL_REGIONS)
        & (held["variable"] == HELD_AT_YEAR)
        & (held["year"] <= year)
    ]
    if rows.empty:
        return None
    return int(rows.sort_values("year")["value"].iloc[-1])


def input_year(step: str, year: int, years_with_input: Collection[int], held: pd.DataFrame) -> int:
    """Return the year whose inputs ``step`` reads when building ``year``: a held year, or ``year`` itself.

    Raises:
        ValueError: If the step is not held and its input table has no row for ``year``.
    """
    held_at = held_year(held, step, year)
    if held_at is not None:
        return held_at
    if year not in years_with_input:
        raise ValueError(
            f"step {step!r} has no input for {year} and no held row for it in {HELD_STEPS.name}; "
            "give the step a forward input or hold it at a past year"
        )
    return year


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


def electricity_use_factors(
    world: pymrio.IOSystem,
    base: pymrio.IOSystem,
    generation: pd.DataFrame,
    products: list[str],
    year: int,
    base_year: int = BASE_YEAR,
) -> dict[str, float]:
    """Return {region: factor on electricity bought} that brings its generation to the observed change.

    Args:
        world: The calculated world of ``year`` with every other step applied.
        base: The calculated base-year table.
        generation: Observed generation by region, year and product.
        products: The electricity products the record covers.
        year: The target year.
        base_year: The table's year.
    """
    model = region_generation_twh(world, products)
    table = region_generation_twh(base, products)
    factors: dict[str, float] = {}
    for region in world.get_regions():
        observed_base = sum(generation_twh(generation, region, base_year).values())
        observed_target = sum(generation_twh(generation, region, year).values())
        factors[region] = electricity_use_factor(model[region], table[region], observed_base, observed_target)
    return factors


def apply_electricity_use(world: pymrio.IOSystem, products: list[str], factors: Mapping[str, float]) -> pymrio.IOSystem:
    """Scale electricity bought from each region by its factor, and re-solve."""
    scaled = world
    for region, factor in factors.items():
        scaled = scale_electricity_use(scaled, region, products, factor)
    return recalculate_from_technical_coefficients(scaled)


def set_electricity_use(
    world: pymrio.IOSystem,
    base: pymrio.IOSystem,
    generation: pd.DataFrame,
    products: list[str],
    year: int,
    base_year: int = BASE_YEAR,
) -> tuple[pymrio.IOSystem, dict[str, float]]:
    """Scale each region's electricity use so its generation has changed as observed.

    Returns:
        The re-solved world, and {region: the factor applied to electricity bought}.
    """
    factors = electricity_use_factors(world, base, generation, products, year, base_year)
    return apply_electricity_use(world, products, factors), factors


def held_use_factors(
    base: pymrio.IOSystem,
    held_at: int,
    inputs: WalkInputs,
    steps: tuple[str, ...] = STEPS,
    base_year: int = BASE_YEAR,
) -> dict[str, float]:
    """Return the electricity-use factors of ``held_at``, found with the same other steps applied.

    Builds the world of ``held_at`` without the use step, which is a full solve: a run
    finds this once and passes it to :func:`walk_to` for every held year.
    """
    other_steps = tuple(step for step in steps if step != ELECTRICITY_USE)
    world = walk_to(base, held_at, inputs, other_steps, base_year)
    products = list(inputs.technology_class)
    return electricity_use_factors(world, base, inputs.generation, products, held_at, base_year)


def walk_to(
    base: pymrio.IOSystem,
    year: int,
    inputs: WalkInputs,
    steps: tuple[str, ...] = STEPS,
    base_year: int = BASE_YEAR,
    use_factors: Mapping[str, float] | None = None,
) -> pymrio.IOSystem:
    """Return the calculated world of ``year``, built from the base-year table.

    Args:
        base: The calculated base-year table. Not mutated.
        year: The year to build. Every step needs an input for it or a held row.
        inputs: The driver tables, from :func:`load_walk_inputs`.
        steps: Which steps to apply. Order in this tuple does not matter; they are applied
            in the order of ``STEPS``.
        base_year: The table's year.
        use_factors: Where the use step is held, the factors of its held year from
            :func:`held_use_factors`. Found here if not given, at the cost of a solve.

    Raises:
        ValueError: If a step is named that does not exist, or a step has no input for
            ``year`` and no held row.
    """
    unknown = sorted(set(steps) - set(STEPS))
    if unknown:
        raise ValueError(f"unknown steps {unknown}; the built steps are {list(STEPS)}")
    products = list(inputs.technology_class)
    economy_years = set(inputs.economy["year"]) if ECONOMY_SIZE in steps or SPENDING_MIX in steps else set()
    generation_years = set(inputs.generation["year"]) if ELECTRICITY_MIX in steps or ELECTRICITY_USE in steps else set()
    world = base
    recipes_changed = False

    if ELECTRICITY_MIX in steps:
        mix_year = input_year(ELECTRICITY_MIX, year, generation_years, inputs.held)
        regions = list(base.get_regions())
        generation = with_world(inputs.generation)
        recipes = build_recipes(inputs.technology_costs, inputs.capacity, generation, regions, mix_year)
        world, _ = shift_all_regions(base, inputs.generation, inputs.technology_class, mix_year, recipes, base_year)
        recipes_changed = True
    if ECONOMY_SIZE in steps:
        economy_year = input_year(ECONOMY_SIZE, year, economy_years, inputs.held)
        world = scale_economies(world, growth_factors(inputs.economy, economy_year, base_year))
    if SPENDING_MIX in steps:
        spending_year = input_year(SPENDING_MIX, year, economy_years, inputs.held)
        world = shift_all_spending(world, inputs.elasticities, income_changes(inputs.economy, spending_year, base_year))

    if recipes_changed:
        world = recalculate_from_technical_coefficients(world)
    elif world is not base:
        world = recalculate_from_final_demand(world)
    if ELECTRICITY_USE in steps:
        use_year = input_year(ELECTRICITY_USE, year, generation_years, inputs.held)
        if use_year == year:
            world, _ = set_electricity_use(world, base, inputs.generation, products, year, base_year)
        else:
            factors = use_factors or held_use_factors(base, use_year, inputs, steps, base_year)
            world = apply_electricity_use(world, products, factors)
    return world


def production_co2_gt(mrio: pymrio.IOSystem) -> dict[str, float]:
    """Return {region: CO2 emitted in the region, in Gt}: its industries plus its households."""
    account = getattr(mrio, GHG_EXTENSION)
    industry = account.F.loc[CO2_STRESSOR].groupby(level=0).sum()
    households = account.F_Y.loc[CO2_STRESSOR].groupby(level=0).sum()
    return ((industry + households) * GT_PER_GG).to_dict()


def curve_rows(run: str, year: int, co2: Mapping[str, float]) -> list[dict]:
    """Rows of the CO2 curve for one run and year: one per region, and the world total."""
    totals = dict(co2) | {WORLD: sum(co2.values())}
    return [{"run": run, "year": year, "region": region, "co2_gt": value} for region, value in totals.items()]


def input_files(force_fallback_gdp: bool = False, fetched: Path = OECD_GDP_TABLE) -> tuple[Path, ...]:
    """The tables a run reads: the committed ones, and the fetched OECD GDP table when it is used."""
    if gdp_source(force_fallback_gdp, fetched) == GDP_SOURCE_FETCHED:
        return (*INPUT_FILES, fetched)
    return INPUT_FILES


def walk_stamp(steps: tuple[str, ...] = STEPS, files: tuple[Path, ...] | None = None) -> str:
    """Return a short fingerprint of a walk: its steps and the contents of its input tables.

    Two worlds with the same stamp were built from the same assumptions. Change a ledger
    row or the list of steps and the stamp changes, so a cached snapshot or an exported
    tape table can say which baseline it belongs to. ``files`` defaults to the tables of
    the default run (:func:`input_files`), so a walk on the fetched GDP path has a
    different stamp from one on the fallback.
    """
    digest = hashlib.sha256()
    digest.update(",".join(step for step in STEPS if step in steps).encode())
    for path in files if files is not None else input_files():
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


def walk_run(
    base: pymrio.IOSystem,
    run: str,
    inputs: WalkInputs,
    stamp: str,
    worlds_path: Path,
    save_years: tuple[int, ...] = (),
    years: tuple[int, ...] = SNAPSHOT_YEARS,
) -> list[dict]:
    """Build every snapshot year of one run; return its curve rows and save the years asked for."""
    rows = curve_rows(run, BASE_YEAR, production_co2_gt(base))
    factors_by_held_year: dict[int, dict[str, float]] = {}
    for year in years:
        held_at = held_year(inputs.held, ELECTRICITY_USE, year)
        if held_at is not None and held_at not in factors_by_held_year:
            factors_by_held_year[held_at] = held_use_factors(base, held_at, inputs)
        world = walk_to(base, year, inputs, use_factors=factors_by_held_year.get(held_at) if held_at else None)
        co2 = production_co2_gt(world)
        rows += curve_rows(run, year, co2)
        saved = ""
        if year in save_years:
            saved = f"; saved to {save_snapshot(world, year, worlds_path, stamp, STEPS)}"
        print(f"{run} {year}: world {sum(co2.values()):.2f} Gt{saved}")
    return rows


def main() -> None:
    """Build both runs to 2100, write the CO2 curve, and cache the saved years of run ``walk``."""
    worlds_path = Path(load_config()["data"]["worlds_path"])
    base = pymrio.load_all(worlds_path / BASELINE_NAME)
    rows: list[dict] = []
    record: dict = {"steps": list(STEPS), "runs": {}}
    for run, force_fallback in RUNS.items():
        stamp = walk_stamp(STEPS, input_files(force_fallback))
        record["runs"][run] = {"stamp": stamp, "gdp_source": gdp_source(force_fallback)}
        print(f"Run {run}: walk {stamp}, GDP after 2025 from {gdp_source(force_fallback)}")
        save_years = SAVED_YEARS if not force_fallback else ()
        rows += walk_run(base, run, load_walk_inputs(force_fallback), stamp, worlds_path, save_years)
    pd.DataFrame(rows).to_csv(worlds_path / CURVE_FILE, index=False)
    (worlds_path / RECORD_FILE).write_text(json.dumps(record, indent=2))
    print(f"Wrote {worlds_path / CURVE_FILE} and {RECORD_FILE}")


if __name__ == "__main__":
    main()
