"""The baseline walk: apply the built steps in order and return the world of a given year.

This is the one place that knows the order of the steps and how each is fed. The hindcast
calls it for the years that have happened; the forward walk calls it for the years that
have not, with inputs that are assumptions in place of observations.

The steps, in the order they are named in ``STEPS``:

1. ``economy_size`` — each region's final demand scaled by its real GDP growth.
2. ``spending_mix`` — each household basket moved by growth in income per head.
3. ``electricity_mix`` — each region's generation moved, source by source, by its change
   since the base year; wind and solar follow recipes from outside the table.
4. ``materials`` — steel and cement made in each region set to tonnes: the record's to 2023,
   then a rule on income and build speed (``jobs/materials.py``).
5. ``electricity_use`` — electricity bought per unit of output set so that each region
   generates what the record says, and after it what it needs (``jobs/electricity_use.py``,
   ``jobs/electricity_demand.py``).
6. ``road_transport`` — the CO2 of road fuel, wherever it is burnt: the record's to 2023, then a rule
   on driving, fuel per km and electric vehicles (``jobs/road_transport.py``). Emission rates only.
   What electric vehicles draw joins the need for electricity after 2025.
7. ``buildings``, ``aviation_shipping`` and ``other_fuel`` — the same for fuel burnt in homes and services
   (``jobs/buildings.py``), by aircraft and ships (``jobs/aviation_shipping.py``), and by the rest of industry,
   heat plants, farms, railways and waste (``jobs/other_fuel.py``).
8. ``crude_intensity`` — what is left: CO2 per tonne of steel and per tonne of cement's fuel, and per unit
   of fuel supply, each moved at one rate a year (``engine/emission_rates.py``). Refineries, mines and gas networks then
   emit only for the fuel still burnt (``jobs/fuel_supply.py``), so it comes last. It changes no output.

A call may name any subset, which is how the hindcast shows what each step adds and how a
leave-one-out test is run. Whatever is named is always applied in the order above.

Every snapshot is built from the base-year table, not from the snapshot before it. The
steps built so far each read a level for the target year (GDP, generation by source, a
rate compounded from 2011), so nothing is gained by chaining, and a year can be rebuilt on
its own.

**After 2025.** The two economy steps read GDP and population to 2100, and the intensity
step has a rate for every year. The two electricity steps read generation by region and
source, which is extended past the record when a run starts (:func:`with_forward_electricity`):
the need for electricity from income, data centres and electric vehicles (``jobs/electricity_demand.py``), clean
supply from named rules and fossil plants for the rest (``jobs/electricity_forward.py``). A
row of ``data/baseline/held_steps.csv`` can still hold a step at a past year, and a held row
wins over the forward rows. The committed table holds nothing at present; run ``growth_only``
holds both electricity steps at 2025 with rows made in code.

Run with ``just walk-baseline``. It builds 2015, 2019, 2025 and every fifth year from 2030
to 2100 (and 2023, the last year of the sector record, for run ``walk``), in three runs, then
one run for each step left out (``RUNS``): ``walk``, every step on the default economy inputs (the
OECD's GDP path when its table has been fetched); ``walk_fallback_gdp``, the same on the
committed fallback GDP, which is what a fresh clone walks; and ``growth_only``, economy
size and spending mix alone, with the electricity steps held at 2025 and no intensity
step, the curve every later step is measured against. Each ``without_<step>`` run is the full walk with
that one step left out, at 2025, 2050 and 2100 only: the scoreboard's weight of each step.
World and regional CO2 for every
year of every run go to ``<worlds_path>/walk_co2.csv``, with ``walk_co2.json`` beside it
naming each run's stamp, steps and GDP source. Full snapshots are saved only for 2015,
2019, 2025, 2040, 2050, 2060 and 2100 of run ``walk``: each is about 117 MB, and nothing yet reads the
years between.

Run ``walk`` also writes two small files beside the curve for the scoreboard:
``walk_sectors.csv`` (``run, year, region, sector, co2_gt``: CO2 by region and comparison group
in 2011 and 2023) and ``walk_electricity.csv`` (``run, year, region, twh``: generation, observed
to 2025 and the walk's need after, in 2011, 2025, 2050 and 2100).

References:
  - docs/design/baseline_walk.md — the design, and "How the walk is built to be re-run"
  - docs/design/how_we_predict_the_future.md — what each step reads and assumes
"""

import hashlib
import json
from collections.abc import Collection, Mapping
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace
from pathlib import Path

import pandas as pd
import pymrio

from redworlds.config import load_config
from redworlds.engine.economy import scale_economies
from redworlds.engine.emission_rates import apply_intensity
from redworlds.engine.io_tables import (
    CO2_STRESSOR,
    GHG_EXTENSION,
    recalculate_from_final_demand,
    recalculate_from_technical_coefficients,
)
from redworlds.engine.need import NeedCurve
from redworlds.engine.spending import shift_spending_mix
from redworlds.jobs.aviation_shipping import (
    AVIATION_SHIPPING,
    AVIATION_SHIPPING_LEDGER,
    AVIATION_SHIPPING_NEED,
    AviationShippingPath,
    apply_aviation_shipping,
    load_aviation_shipping_path,
)
from redworlds.jobs.build_baseline import TABLE_FORMAT, WALK_BASE_NAME
from redworlds.jobs.buildings import (
    BUILDINGS_LEDGER,
    BUILDINGS_NEED,
    BUILDINGS_STEP,
    HEATING_ELECTRICITY,
    BuildingsPath,
    apply_buildings,
    load_buildings_path,
)
from redworlds.jobs.electricity_demand import DEMAND_LEDGER, demand_drivers, demand_parts, load_need_curve, total_demand
from redworlds.jobs.electricity_forward import (
    FORWARD_LEDGER,
    FOSSIL_CAPACITY,
    RECORD_LAST_YEAR,
    ForwardRule,
    forward_electricity_tables,
    forward_rule,
    load_forward_ledger,
    load_fossil_capacity,
    start_totals,
)
from redworlds.jobs.electricity_use import apply_electricity_use, electricity_use_factors, set_electricity_use
from redworlds.jobs.fuel_supply import follow_fuel_burnt
from redworlds.jobs.hindcast_electricity import load_generation_targets, shift_all_regions
from redworlds.jobs.ledger import STATED_LEDGER, load_ledger
from redworlds.jobs.materials import (
    MATERIALS,
    MATERIALS_LEDGER,
    MaterialsInputs,
    apply_materials,
    load_materials_inputs,
    process_shares,
)
from redworlds.jobs.other_fuel import (
    OTHER_FUEL,
    OTHER_FUEL_NEED,
    OtherFuelPath,
    apply_other_fuel,
    load_other_fuel_path,
)
from redworlds.jobs.prepare_economy import GDP_SOURCE_FETCHED, OECD_GDP_TABLE, gdp_source, growth_factors, load_economy
from redworlds.jobs.prepare_electricity import BASELINE_DATA, load_source_concordance
from redworlds.jobs.prepare_materials import MATERIAL_HISTORY
from redworlds.jobs.prepare_sector_co2 import LAST_YEAR as SECTOR_RECORD_LAST_YEAR
from redworlds.jobs.prepare_sector_co2 import SECTOR_CO2
from redworlds.jobs.prepare_spending import ELASTICITY_LEDGER, product_elasticities
from redworlds.jobs.prepare_usable_solar_wind import usable_file, usable_source
from redworlds.jobs.road_transport import (
    ROAD_ELECTRICITY,
    ROAD_LEDGER,
    ROAD_NEED,
    ROAD_TRANSPORT,
    RoadPath,
    apply_road_transport,
    load_road_path,
)
from redworlds.jobs.sector_groups import (
    CRUDE_INTENSITY,
    HOUSEHOLD_GROUP,
    INTENSITY_RATES,
    SECTOR_CONCORDANCE,
    load_intensity_rates,
    load_rate_groups,
    load_sector_concordance,
    model_co2_by_group,
    road_part,
    split_road_co2,
)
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
# 2040 and 2050 are the two years the game may open in, and the tapes are solved in 2060 and 2100
# as well (jobs/opening_world.py).
SAVED_YEARS: tuple[int, ...] = (2015, 2019, 2025, 2040, 2050, 2060, 2100)
# Each run holds a few worlds of about 120 MB; three at a time is comfortable in 16 GB.
PARALLEL_RUNS: int = 3
# The leave-one-out runs build only these years: each is a full solve on the 7-region table.
LEAVE_ONE_OUT_YEARS: tuple[int, ...] = (2025, 2050, 2100)
# Run ``walk`` also builds the last year of the sector record, to be set against it.
WALK_YEARS: tuple[int, ...] = tuple(sorted({*SNAPSHOT_YEARS, SECTOR_RECORD_LAST_YEAR}))
SECTOR_YEARS: tuple[int, ...] = (BASE_YEAR, SECTOR_RECORD_LAST_YEAR)
ELECTRICITY_OUT_YEARS: tuple[int, ...] = (BASE_YEAR, 2025, 2050, 2100)

ECONOMY_SIZE: str = "economy_size"
SPENDING_MIX: str = "spending_mix"
ELECTRICITY_MIX: str = "electricity_mix"
ELECTRICITY_USE: str = "electricity_use"
STEPS: tuple[str, ...] = (
    ECONOMY_SIZE,
    SPENDING_MIX,
    ELECTRICITY_MIX,
    MATERIALS,
    ELECTRICITY_USE,
    ROAD_TRANSPORT,
    BUILDINGS_STEP,
    AVIATION_SHIPPING,
    OTHER_FUEL,
    CRUDE_INTENSITY,
)

ECONOMY_LEDGER = BASELINE_DATA / "economy.csv"
GENERATION_LEDGER = BASELINE_DATA / "electricity_generation.csv"
HELD_STEPS = BASELINE_DATA / "held_steps.csv"
# The committed tables a walk reads. Their contents, with the steps applied, are what the
# version stamp is made from; input_files adds the tables that have a fetched version and a stand-in.
# STATED_LEDGER is read by no step: it is in the stamp so that a stated row, changed, marks
# the walk as resting on different assumptions.
INPUT_FILES: tuple[Path, ...] = (
    ECONOMY_LEDGER,
    ELASTICITY_LEDGER,
    GENERATION_LEDGER,
    CAPACITY,
    TECHNOLOGY_COSTS,
    HELD_STEPS,
    FORWARD_LEDGER,
    DEMAND_LEDGER,
    FOSSIL_CAPACITY,
    MATERIAL_HISTORY,
    MATERIALS_LEDGER,
    SECTOR_CO2,
    ROAD_NEED,
    ROAD_LEDGER,
    BUILDINGS_NEED,
    BUILDINGS_LEDGER,
    AVIATION_SHIPPING_NEED,
    AVIATION_SHIPPING_LEDGER,
    OTHER_FUEL_NEED,
    INTENSITY_RATES,
    SECTOR_CONCORDANCE,
    STATED_LEDGER,
)

HELD_AT_YEAR: str = "held_at_year"
HELD_COLUMNS: list[str] = [
    "step",
    "region",
    "year",
    "variable",
    "value",
    "unit",
    "status",
    "kind",
    "tier",
    "source",
    "licence",
]
ALL_REGIONS: str = "World"

GT_PER_GG: float = 1e-6
WORLD: str = "World"
CURVE_FILE: str = "walk_co2.csv"
RECORD_FILE: str = "walk_co2.json"
SECTORS_FILE: str = "walk_sectors.csv"
ELECTRICITY_FILE: str = "walk_electricity.csv"


@dataclass(frozen=True)
class Run:
    """One run of the walk to 2100.

    Attributes:
        name: The run's name in the curve file.
        force_fallback_gdp: Walk on the committed fallback GDP even if the OECD path is fetched.
        steps: The steps applied.
        held_at_2025: Steps held at 2025 from 2026 on in this run, by held rows made in code.
        years: The years built (the base year is always in the curve).
    """

    name: str
    force_fallback_gdp: bool = False
    steps: tuple[str, ...] = STEPS
    held_at_2025: tuple[str, ...] = ()
    years: tuple[int, ...] = SNAPSHOT_YEARS


GROWTH_ONLY_STEPS: tuple[str, ...] = (ECONOMY_SIZE, SPENDING_MIX, ELECTRICITY_MIX, ELECTRICITY_USE)
RUNS: tuple[Run, ...] = (
    Run("walk", years=WALK_YEARS),
    Run("walk_fallback_gdp", force_fallback_gdp=True),
    # The frame every later step is measured against: growth alone, electricity held at 2025.
    Run("growth_only", steps=GROWTH_ONLY_STEPS, held_at_2025=(ELECTRICITY_MIX, ELECTRICITY_USE)),
    # The full walk with one step left out: what each step is worth (scoreboard section 4).
    *(
        Run(f"without_{step}", steps=tuple(other for other in STEPS if other != step), years=LEAVE_ONE_OUT_YEARS)
        for step in STEPS
    ),
)


@dataclass(frozen=True)
class GridInputs:
    """What the electricity steps read to go past the record.

    Attributes:
        drivers: {region: income per head and population by year}, from the record's last year.
        need_curve: Electricity per head against income.
        fossil_capacity: Installed coal, gas and oil capacity by region and year.
    """

    drivers: dict[str, pd.DataFrame]
    need_curve: NeedCurve
    fossil_capacity: pd.DataFrame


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
        intensity_rates: The crude intensity step's rates by region, group and period.
        product_groups: {EXIOBASE product: group}, which rate each product takes.
        materials: Steel and cement by region and year, or None where the step is not walked.
        grid: What electricity after the record is worked out from, or None in a walk that stops there.
        road: Road transport's path by region and year, or None where the step is not walked.
        buildings: The path of fuel burnt in buildings, or None where the step is not walked.
        aviation_shipping: The path of aircraft and ships, or None where the step is not walked.
        other_fuel: The paths of the other uses of fuel, or None where the step is not walked.
    """

    economy: pd.DataFrame
    elasticities: dict[str, dict[str, float]]
    generation: pd.DataFrame
    capacity: pd.DataFrame
    technology_costs: pd.DataFrame
    technology_class: dict[str, str]
    held: pd.DataFrame
    intensity_rates: pd.DataFrame
    product_groups: dict[str, str]
    materials: MaterialsInputs | None = None
    grid: GridInputs | None = None
    road: RoadPath | None = None
    buildings: BuildingsPath | None = None
    aviation_shipping: AviationShippingPath | None = None
    other_fuel: OtherFuelPath | None = None


def load_walk_base(worlds_path: Path | None = None) -> pymrio.IOSystem:
    """Load the cached base-year table, with road transport's CO2 in an account of its own."""
    folder = worlds_path or Path(load_config()["data"]["worlds_path"])
    return split_road_co2(pymrio.load_all(folder / WALK_BASE_NAME))


def load_held_steps(path: Path = HELD_STEPS) -> pd.DataFrame:
    """Load the rows that hold a step at a past year's value; a table with no rows is allowed."""
    held = pd.read_csv(path, comment="#")
    if list(held.columns) != HELD_COLUMNS:
        raise ValueError(f"{path.name} must have the columns {HELD_COLUMNS}; found {list(held.columns)}")
    return held


def held_rows(steps: Collection[str], held_at: int = RECORD_LAST_YEAR, source: str = "") -> pd.DataFrame:
    """Return held rows, made in code, that hold each step at ``held_at`` from the year after on."""
    rows = [
        {
            "step": step,
            "region": ALL_REGIONS,
            "year": held_at + 1,
            "variable": HELD_AT_YEAR,
            "value": held_at,
            "unit": "year",
            "status": "held",
            "kind": "background",
            "tier": "committed",
            "source": source,
            "licence": "CC BY-SA 4.0",
        }
        for step in steps
    ]
    return pd.DataFrame(rows, columns=HELD_COLUMNS)


def load_walk_inputs(force_fallback_gdp: bool = False) -> WalkInputs:
    """Load the driver tables; GDP after 2025 as ``load_economy`` chooses, or the fallback if forced."""
    economy = load_economy(force_fallback_gdp)
    materials = load_materials_inputs(economy)
    grid = GridInputs(
        demand_drivers(materials.history, economy, RECORD_LAST_YEAR), load_need_curve(), load_fossil_capacity()
    )
    return WalkInputs(
        economy=economy,
        elasticities=product_elasticities(),
        generation=load_generation_targets(),
        capacity=load_capacity(),
        technology_costs=load_technology_costs(),
        technology_class=load_source_concordance().set_index("exiobase_product")["technology_class"].to_dict(),
        held=load_held_steps(),
        intensity_rates=load_intensity_rates(),
        product_groups=load_rate_groups(),
        materials=materials,
        grid=grid,
        road=load_road_path(materials.history, economy),
        buildings=load_buildings_path(materials.history, economy),
        aviation_shipping=load_aviation_shipping_path(materials.history, economy),
        other_fuel=load_other_fuel_path(materials.history, economy),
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


def held_use_factors(
    base: pymrio.IOSystem,
    held_at: int,
    inputs: WalkInputs,
    steps: tuple[str, ...] = STEPS,
    base_year: int = BASE_YEAR,
) -> dict[str, float]:
    """Return the electricity-use factors of ``held_at``, found with the same other steps applied.

    Builds the world of ``held_at`` without the use step, which is a full solve: a run
    finds this once and passes it to :func:`walk_to` for every held year. The steps
    that change emission rates and not output are left out too, since the factors are the same without them.
    """
    rate_steps = (ROAD_TRANSPORT, BUILDINGS_STEP, AVIATION_SHIPPING, OTHER_FUEL, CRUDE_INTENSITY)
    other_steps = tuple(step for step in steps if step not in (ELECTRICITY_USE, *rate_steps))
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
        use_factors: Where the use step is held, the factors of its held year
            (:func:`held_use_factors`; found here if not given, at the cost of a solve).
            Read in no other year.

    Raises:
        ValueError: If a step is named that does not exist, or a step has no input for
            ``year`` and no held row.
    """
    unknown = sorted(set(steps) - set(STEPS))
    if unknown:
        raise ValueError(f"unknown steps {unknown}; the built steps are {list(STEPS)}")
    economy_years = set(inputs.economy["year"]) if ECONOMY_SIZE in steps or SPENDING_MIX in steps else set()
    generation_years = set(inputs.generation["year"]) if ELECTRICITY_MIX in steps else set()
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
    if MATERIALS in steps:
        world = apply_materials(world, base, materials_inputs(inputs), materials_year(inputs, year))
    if ELECTRICITY_USE in steps:
        world = electricity_use_step(world, base, year, inputs, steps, base_year, use_factors)
    if ROAD_TRANSPORT in steps:
        road = road_inputs(inputs)
        world = apply_road_transport(
            world, base, road, input_year(ROAD_TRANSPORT, year, set(road.co2.index), inputs.held)
        )
    if BUILDINGS_STEP in steps:
        buildings = buildings_inputs(inputs)
        world = apply_buildings(
            world, base, buildings, input_year(BUILDINGS_STEP, year, set(buildings.co2.index), inputs.held)
        )
    if AVIATION_SHIPPING in steps:
        trips = aviation_shipping_inputs(inputs)
        world = apply_aviation_shipping(
            world, base, trips, input_year(AVIATION_SHIPPING, year, set(trips.aviation.index), inputs.held)
        )
    if OTHER_FUEL in steps:
        other_fuel = other_fuel_inputs(inputs)
        known = set(next(iter(other_fuel.values())).index)
        world = apply_other_fuel(world, base, other_fuel, input_year(OTHER_FUEL, year, known, inputs.held))
    if CRUDE_INTENSITY in steps:
        world = apply_crude_step(world, base, inputs.intensity_rates, year, inputs, steps)
    return world


def apply_crude_step(
    world: pymrio.IOSystem,
    base: pymrio.IOSystem,
    rates: pd.DataFrame,
    year: int,
    inputs: WalkInputs,
    steps: tuple[str, ...] = STEPS,
) -> pymrio.IOSystem:
    """Apply the last step to a calculated world with every other step on: the rates, then the fuel chain.

    Args:
        world: The world without this step. Not mutated.
        base: The calculated base-year table.
        rates: Rate rows, as ``engine.emission_rates.group_factors`` reads them.
        year: The year being built.
        inputs: The driver tables.
        steps: The run's steps.
    """
    world = apply_intensity(
        world,
        rates,
        year,
        inputs.product_groups,
        HOUSEHOLD_GROUP,
        untouched_shares=untouched_shares(inputs, steps, year),
        untouched_part=road_part(world),
    )
    return follow_fuel_burnt(world, base, inputs.product_groups)


def materials_inputs(inputs: WalkInputs) -> MaterialsInputs:
    """Return the materials step's inputs, or fail clearly where a walk names the step without them."""
    if inputs.materials is None:
        raise ValueError(f"step {MATERIALS!r} is named but the walk's inputs hold no materials")
    return inputs.materials


def materials_year(inputs: WalkInputs, year: int) -> int:
    """Return the year whose tonnes the materials step reads: a held year, or ``year`` itself."""
    return input_year(MATERIALS, year, set(materials_inputs(inputs).tonnes.columns), inputs.held)


def road_inputs(inputs: WalkInputs) -> RoadPath:
    """Return road transport's path, or fail clearly where a walk names the step without it."""
    if inputs.road is None:
        raise ValueError(f"step {ROAD_TRANSPORT!r} is named but the walk's inputs hold no road path")
    return inputs.road


def buildings_inputs(inputs: WalkInputs) -> BuildingsPath:
    """Return the buildings path, or fail clearly where a walk names the step without it."""
    if inputs.buildings is None:
        raise ValueError(f"step {BUILDINGS_STEP!r} is named but the walk's inputs hold no buildings path")
    return inputs.buildings


def aviation_shipping_inputs(inputs: WalkInputs) -> AviationShippingPath:
    """Return the path of aircraft and ships, or fail clearly where a walk names the step without it."""
    if inputs.aviation_shipping is None:
        raise ValueError(
            f"step {AVIATION_SHIPPING!r} is named but the walk's inputs hold no aviation and shipping path"
        )
    return inputs.aviation_shipping


def other_fuel_inputs(inputs: WalkInputs) -> OtherFuelPath:
    """Return the paths of other fuel, or fail clearly where a walk names the step without them."""
    if inputs.other_fuel is None:
        raise ValueError(f"step {OTHER_FUEL!r} is named but the walk's inputs hold no path for other fuel")
    return inputs.other_fuel


def untouched_shares(inputs: WalkInputs, steps: tuple[str, ...], year: int) -> dict[tuple[str, str], float]:
    """Return the shares of CO2 the crude step leaves alone: cement's chemistry, where the materials step sets it."""
    if MATERIALS not in steps:
        return {}
    return process_shares(materials_inputs(inputs), materials_year(inputs, year))


def electricity_use_step(
    world: pymrio.IOSystem,
    base: pymrio.IOSystem,
    year: int,
    inputs: WalkInputs,
    steps: tuple[str, ...],
    base_year: int,
    use_factors: Mapping[str, float] | None,
) -> pymrio.IOSystem:
    """Apply the use step to a calculated world: a held year's factors, or the year's own generation.

    A held row wins. Otherwise each region's electricity use is set so that it generates what the
    generation table says for ``year``: observed to the record's last year, and after it the need
    worked out in ``jobs/electricity_demand.py``.
    """
    products = list(inputs.technology_class)
    held_at = held_year(inputs.held, ELECTRICITY_USE, year)
    if held_at is not None:
        factors = use_factors or held_use_factors(base, held_at, inputs, steps, base_year)
        return apply_electricity_use(world, products, factors)
    input_year(ELECTRICITY_USE, year, set(inputs.generation["year"]), inputs.held)
    world, _ = set_electricity_use(world, base, inputs.generation, products, year, base_year)
    return world


def grid_inputs(inputs: WalkInputs) -> GridInputs:
    """Return what electricity after the record is worked out from, or fail clearly where it was not loaded."""
    if inputs.grid is None:
        raise ValueError("electricity after the record is asked for but the walk's inputs hold no grid")
    return inputs.grid


def electricity_need(inputs: WalkInputs, rule: ForwardRule, steps: tuple[str, ...] = STEPS) -> dict[str, pd.DataFrame]:
    """Return {part: TWh by year and region} of the electricity needed after the record.

    A step that moves a use of fuel to electricity adds a part, in a run that applies it: electric
    vehicles where ``road_transport`` is in ``steps``, electric heating where ``buildings`` is.
    """
    extra: dict[str, pd.DataFrame] = {}
    if ROAD_TRANSPORT in steps:
        extra[ROAD_ELECTRICITY] = road_inputs(inputs).electricity
    if BUILDINGS_STEP in steps:
        extra[HEATING_ELECTRICITY] = buildings_inputs(inputs).electricity
    grid = grid_inputs(inputs)
    return demand_parts(start_totals(inputs.generation), grid.drivers, grid.need_curve, rule.data_centres, extra)


def with_forward_electricity(
    inputs: WalkInputs,
    rule: ForwardRule,
    steps: tuple[str, ...] = STEPS,
    clean_planned_for: pd.DataFrame | None = None,
) -> WalkInputs:
    """Return the inputs with generation and capacity extended past the record.

    Args:
        inputs: The driver tables.
        rule: The forward rule (a case of :func:`electricity_forward.forward_rule`).
        steps: The run's steps, some of which add to the need (:func:`electricity_need`).
        clean_planned_for: The need clean supply was planned for, where that is not this walk's own.
            Fossil plants then take the difference.
    """
    generation, capacity = forward_electricity_tables(
        inputs.generation,
        inputs.capacity,
        inputs.economy,
        inputs.technology_class,
        rule,
        total_demand(electricity_need(inputs, rule, steps)),
        grid_inputs(inputs).fossil_capacity,
        clean_planned_for,
    )
    return replace(inputs, generation=generation, capacity=capacity)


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


def sector_rows(run: str, year: int, co2_by_group: pd.Series) -> list[dict]:
    """Rows of the sector file for one run and year: CO2 by region and comparison group, in Gt."""
    table = co2_by_group.rename("co2_gt").reset_index()
    return [
        {"run": run, "year": year, "region": row["region"], "sector": row["sector"], "co2_gt": row["co2_gt"]}
        for _, row in table.iterrows()
    ]


def electricity_rows(run: str, generation: pd.DataFrame, years: Collection[int]) -> list[dict]:
    """Rows of the electricity file: TWh generated by region and year, summed over products, and the world."""
    rows: list[dict] = []
    for year in years:
        by_region = generation[generation["year"] == year].groupby("region")["value"].sum()
        totals = by_region.to_dict() | {WORLD: float(by_region.sum())}
        rows += [{"run": run, "year": year, "region": region, "twh": twh} for region, twh in totals.items()]
    return rows


@dataclass(frozen=True)
class RunOutput:
    """What one run gives back: its curve rows, and (when asked for) its sector and electricity rows."""

    curve: list[dict]
    sectors: list[dict]
    electricity: list[dict]


def input_files(force_fallback_gdp: bool = False, fetched: Path = OECD_GDP_TABLE) -> tuple[Path, ...]:
    """The tables a run reads: the committed ones, solar and wind's reach, and the OECD's GDP when it is used."""
    files = (*INPUT_FILES, usable_file())
    if gdp_source(force_fallback_gdp, fetched) == GDP_SOURCE_FETCHED:
        return (*files, fetched)
    return files


def walk_stamp(
    steps: tuple[str, ...] = STEPS, files: tuple[Path, ...] | None = None, held: pd.DataFrame | None = None
) -> str:
    """Return a short fingerprint of a walk: its steps, the contents of its input tables, and held rows made in code.

    Two worlds with the same stamp were built from the same assumptions. Change a ledger
    row or the list of steps and the stamp changes, so a cached snapshot or an exported
    tape table can say which baseline it belongs to. ``files`` defaults to the tables of
    the default run (:func:`input_files`), so a walk on the fetched GDP path has a
    different stamp from one on the fallback. ``held`` is for rows a run adds in code
    (:func:`held_rows`), which no file carries.
    """
    digest = hashlib.sha256()
    digest.update(",".join(step for step in STEPS if step in steps).encode())
    for path in files if files is not None else input_files():
        digest.update(path.name.encode())
        digest.update(path.read_bytes())
    if held is not None and not held.empty:
        digest.update(held.to_csv(index=False).encode())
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


def run_held_rows(run: Run) -> pd.DataFrame:
    """The held rows a run adds in code: each of its ``held_at_2025`` steps held at 2025."""
    return held_rows(run.held_at_2025, RECORD_LAST_YEAR, f"Run {run.name}: held at 2025 in code (walk_baseline.RUNS)")


def run_inputs(run: Run, inputs: WalkInputs) -> WalkInputs:
    """The inputs of one run: the loaded tables, with the run's own held rows added to the committed ones."""
    added = run_held_rows(run)
    if added.empty:
        return inputs
    held = added if inputs.held.empty else pd.concat([inputs.held, added], ignore_index=True)
    return replace(inputs, held=held)


def walk_run(
    base: pymrio.IOSystem,
    run: Run,
    inputs: WalkInputs,
    rule: ForwardRule,
    stamp: str,
    worlds_path: Path,
    save_years: tuple[int, ...] = (),
    product_sector: Mapping[str, str] | None = None,
) -> RunOutput:
    """Build every year of one run; return its rows and save the years asked for.

    The electricity tables are extended past the record by ``rule`` once for the run; a held
    row still wins over them year by year.
    Given ``product_sector``, the run also returns its CO2 by region and comparison group in
    ``SECTOR_YEARS`` and its generation in ``ELECTRICITY_OUT_YEARS``.
    """
    ahead = with_forward_electricity(inputs, rule, run.steps)
    held_factors: dict[str, float] | None = None
    if ELECTRICITY_USE in run.held_at_2025:
        held_factors = held_use_factors(base, RECORD_LAST_YEAR, inputs, run.steps)
    curve = curve_rows(run.name, BASE_YEAR, production_co2_gt(base))
    sectors: list[dict] = []
    if product_sector is not None:
        sectors += sector_rows(run.name, BASE_YEAR, model_co2_by_group(base, dict(product_sector)))
    for year in run.years:
        world = walk_to(base, year, ahead, run.steps, use_factors=held_factors)
        co2 = production_co2_gt(world)
        curve += curve_rows(run.name, year, co2)
        if product_sector is not None and year in SECTOR_YEARS:
            sectors += sector_rows(run.name, year, model_co2_by_group(world, dict(product_sector)))
        saved = ""
        if year in save_years:
            saved = f"; saved to {save_snapshot(world, year, worlds_path, stamp, run.steps)}"
        print(f"{run.name} {year}: world {sum(co2.values()):.2f} Gt{saved}")
    electricity = []
    if product_sector is not None:
        electricity = electricity_rows(run.name, ahead.generation, ELECTRICITY_OUT_YEARS)
    return RunOutput(curve, sectors, electricity)


def build_run(run: Run, stamp: str) -> RunOutput:
    """Load what one run needs and build it; run ``walk`` also saves snapshots and sector rows."""
    worlds_path = Path(load_config()["data"]["worlds_path"])
    is_walk = run.name == RUNS[0].name
    return walk_run(
        load_walk_base(worlds_path),
        run,
        run_inputs(run, load_walk_inputs(run.force_fallback_gdp)),
        forward_rule(load_forward_ledger()),
        stamp,
        worlds_path,
        SAVED_YEARS if is_walk else (),
        load_sector_concordance() if is_walk else None,
    )


def main() -> None:
    """Build every run to 2100, write the CO2 curve, and cache the saved years of run ``walk``.

    Run ``walk`` also gives the sector and electricity files the scoreboard reads.
    """
    load_ledger()  # every input table's shape, checked before minutes of solving
    worlds_path = Path(load_config()["data"]["worlds_path"])
    rule = forward_rule(load_forward_ledger())
    rows: list[dict] = []
    sectors: list[dict] = []
    electricity: list[dict] = []
    record: dict = {
        "steps": list(STEPS),
        "forward_case": rule.case,
        "usable_solar_wind_source": usable_source(),
        "runs": {},
    }
    for run in RUNS:
        source = gdp_source(run.force_fallback_gdp)
        stamp = walk_stamp(run.steps, input_files(run.force_fallback_gdp), run_held_rows(run))
        record["runs"][run.name] = {"stamp": stamp, "gdp_source": source, "steps": list(run.steps)}
        print(
            f"Run {run.name}: walk {stamp}, GDP after 2025 from {source}, "
            f"solar and wind's reach from {usable_source()}, steps {list(run.steps)}"
        )
    # The runs share nothing but their inputs, so they are built side by side.
    with ProcessPoolExecutor(max_workers=PARALLEL_RUNS) as pool:
        stamps = [record["runs"][run.name]["stamp"] for run in RUNS]
        for output in pool.map(build_run, RUNS, stamps):
            rows += output.curve
            sectors += output.sectors
            electricity += output.electricity
    pd.DataFrame(rows).to_csv(worlds_path / CURVE_FILE, index=False)
    pd.DataFrame(sectors).to_csv(worlds_path / SECTORS_FILE, index=False)
    pd.DataFrame(electricity).to_csv(worlds_path / ELECTRICITY_FILE, index=False)
    (worlds_path / RECORD_FILE).write_text(json.dumps(record, indent=2))
    print(f"Wrote {worlds_path / CURVE_FILE}, {RECORD_FILE}, {SECTORS_FILE} and {ELECTRICITY_FILE}")


if __name__ == "__main__":
    main()
