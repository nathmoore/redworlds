"""The materials step of the baseline walk: steel and cement made in each region, by tonnes.

Up to 2023 the tonnes are the record's (``data/baseline/material_history.csv``). After it they
follow the rule of ``engine/materials.py``: income sets the stock a region wants, the build
speed how fast it closes the gap, and production is new building plus replacement. The
parameters are in ``data/baseline/materials.csv``, written by ``jobs/fit_materials.py``.

Tonnes reach the table as a ratio. The table's output of a region's steel in 2011 is
multiplied by its tonnes in the year over its tonnes in 2011, and purchases are scaled so that
the solved table makes exactly that (``engine.materials.set_product_output``). So the walk's
steel and cement no longer follow GDP.

**Cement's chemistry.** Turning limestone into clinker gives off CO2 whatever the fuel. That
part of the cement product's CO2 (``PROCESS_SHARE``) follows Andrew's record per tonne of
cement and then stays level. It is out of reach of the crude intensity step, whose rates are
about energy.

**Built to be replaced in parts.** Each question is one function: how much stock is wanted,
how fast it is built (:func:`build_speeds`), what is made. A fuller answer to one of them
(a build speed that reads how fast a region's cities grow, say) replaces that function, reads
one more column of :func:`region_drivers`, and leaves the rest alone.

References:
  - docs/design/how_we_predict_the_future.md — "Steel and cement"
  - docs/design/technology_change.md — the test on country histories
"""

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
import pymrio

from redworlds.engine.emission_rates import scale_emission_rates
from redworlds.engine.io_tables import recalculate_from_technical_coefficients
from redworlds.engine.materials import (
    StockCurve,
    flat_build_speed,
    production_path,
    rule_production,
    set_product_output,
    stock_after,
    wanted_stock,
)
from redworlds.jobs.prepare_electricity import BASELINE_DATA
from redworlds.jobs.prepare_materials import (
    CEMENT,
    CEMENT_PROCESS_CO2,
    INCOME,
    MATERIAL_HISTORY,
    POPULATION,
    STEEL,
    load_material_history,
)
from redworlds.jobs.sector_groups import CEMENT_PRODUCT, STEEL_PRODUCT

MATERIALS: str = "materials"  # the step's name in the walk
MATERIALS_LEDGER = BASELINE_DATA / "materials.csv"
MATERIAL_NAMES: tuple[str, ...] = (CEMENT, STEEL)

# The product whose output each material's tonnes set.
PRODUCTS: dict[str, str] = {
    CEMENT: CEMENT_PRODUCT,
    STEEL: STEEL_PRODUCT,
}

BASE_YEAR: int = 2011
RECORD_LAST_YEAR: int = 2023  # the last year with a figure for both materials
INCOME_LAST_YEAR: int = 2022  # the last year of income at purchasing power
LAST_YEAR: int = 2100
PROCESS_LEVEL_YEARS: range = range(2021, 2024)  # their mean CO2 per tonne holds after the record
ALL_REGIONS: str = "World"
# The regional case: each region's own fitted speed. The others give every region still
# building one of the two patterns' speeds (see fit_materials).
CENTRAL: str = "central"
LATIN_AMERICAN: str = "latin_american"
EAST_ASIAN: str = "east_asian"


@dataclass(frozen=True)
class MaterialsInputs:
    """What the step reads.

    Attributes:
        history: The record by region and year (:func:`prepare_materials.load_material_history`).
        parameters: The rows of ``data/baseline/materials.csv``.
        tonnes: Mt made, by (region, material) down and year across, 2011 to 2100.
    """

    history: pd.DataFrame
    parameters: pd.DataFrame
    tonnes: pd.DataFrame


def load_parameters(path: Path = MATERIALS_LEDGER) -> pd.DataFrame:
    """Load the step's parameter rows."""
    return pd.read_csv(path, comment="#")


def parameter(parameters: pd.DataFrame, variable: str, region: str = ALL_REGIONS) -> float:
    """Return one parameter: the region's row, or the world's where the region has none."""
    rows = parameters[parameters["variable"] == variable].set_index("region")["value"]
    return float(rows[region] if region in rows.index else rows[ALL_REGIONS])


def stock_curve(parameters: pd.DataFrame, material: str) -> StockCurve:
    """Return a material's curve of stock against income."""
    return StockCurve(
        ceiling=parameter(parameters, f"{material}_stock_ceiling"),
        half_income=parameter(parameters, f"{material}_half_income"),
        steepness=parameter(parameters, f"{material}_steepness"),
        lifetime=parameter(parameters, f"{material}_lifetime"),
    )


def region_drivers(history: pd.DataFrame, economy: pd.DataFrame, region: str) -> pd.DataFrame:
    """Return what the rule reads for one region: ``income`` and ``population`` by year, 2011 to 2100.

    Income is GDP per head at purchasing power to 2022, then grown as the walk's own GDP per
    head grows. Population is the record's to 2023, then grown as the walk's. The walk's
    economy has a figure every five years after 2025; the years between are filled in evenly.
    """
    record = history[history["region"] == region].set_index("year")
    years = range(BASE_YEAR, LAST_YEAR + 1)
    rows = economy[economy["region"] == region].pivot(index="year", columns="variable", values="value")
    ahead = rows.reindex(years).interpolate()
    income = ahead["GDP"] / ahead["Population"]
    drivers = pd.DataFrame(
        {
            INCOME: record[INCOME].reindex(years),
            POPULATION: record[POPULATION].reindex(years).where(ahead.index <= RECORD_LAST_YEAR),
        }
    )
    drivers[INCOME] = drivers[INCOME].fillna(record[INCOME][INCOME_LAST_YEAR] * income / income[INCOME_LAST_YEAR])
    drivers[POPULATION] = drivers[POPULATION].fillna(
        record[POPULATION][RECORD_LAST_YEAR] * ahead["Population"] / ahead["Population"][RECORD_LAST_YEAR]
    )
    return drivers


def build_speeds(
    parameters: pd.DataFrame, material: str, region: str, drivers: pd.DataFrame, case: str = CENTRAL
) -> pd.Series:
    """Return how fast a region builds in each year: today one flat number per region.

    This is the part to replace when the build speed is to depend on more than the region's
    name. ``drivers`` is already handed in for that.
    """
    name = f"{material}_build_speed"
    speed = parameter(parameters, name, region) if case == CENTRAL else parameter(parameters, f"{name}_{case}")
    return flat_build_speed(speed, drivers)


def region_tonnes(
    history: pd.DataFrame,
    parameters: pd.DataFrame,
    drivers: pd.DataFrame,
    region: str,
    material: str,
    case: str = CENTRAL,
) -> pd.Series:
    """Return one region's Mt of one material a year: the record to 2023, then the rule."""
    made = history[history["region"] == region].set_index("year")[material].loc[:RECORD_LAST_YEAR]
    curve = stock_curve(parameters, material)
    speeds = build_speeds(parameters, material, region, drivers, case)
    before = stock_after(made.loc[: RECORD_LAST_YEAR - 1], curve.lifetime)
    last = drivers.loc[RECORD_LAST_YEAR]
    on_the_rule = rule_production(
        before, wanted_stock(last[INCOME], curve) * last[POPULATION], speeds[RECORD_LAST_YEAR], curve.lifetime
    )
    gap_per_head = (made[RECORD_LAST_YEAR] - on_the_rule) / last[POPULATION]
    ahead = production_path(
        drivers.loc[RECORD_LAST_YEAR + 1 :],
        curve,
        speeds,
        stock_after(made, curve.lifetime),
        gap_per_head,
        parameter(parameters, f"{material}_gap_fade"),
    )
    return pd.concat([made.loc[BASE_YEAR:], ahead])


def material_tonnes(
    history: pd.DataFrame, parameters: pd.DataFrame, economy: pd.DataFrame, cases: Mapping[str, str] | None = None
) -> pd.DataFrame:
    """Return Mt made by (region, material) and year, 2011 to 2100.

    Args:
        history: The record by region and year.
        parameters: The step's parameter rows.
        economy: The walk's GDP and population by region and year.
        cases: {region: build-speed case}; regions not named take their own fitted speed.
    """
    rows = {}
    for region in sorted(history["region"].unique()):
        drivers = region_drivers(history, economy, region)
        for material in MATERIAL_NAMES:
            case = (cases or {}).get(region, CENTRAL)
            rows[(region, material)] = region_tonnes(history, parameters, drivers, region, material, case)
    return pd.DataFrame(rows).T.rename_axis(index=["region", "material"])


def load_materials_inputs(economy: pd.DataFrame, history_path: Path = MATERIAL_HISTORY) -> MaterialsInputs:
    """Load the step's tables and work out the tonnes for every year of the walk's economy."""
    history = load_material_history(history_path)
    parameters = load_parameters()
    return MaterialsInputs(history, parameters, material_tonnes(history, parameters, economy))


def output_targets(base: pymrio.IOSystem, tonnes: pd.DataFrame, year: int) -> dict[tuple[str, str], float]:
    """Return {(region, product): output wanted}: base-year output times the change in tonnes since."""
    assert base.x is not None
    output = base.x.iloc[:, 0]
    ratios = tonnes[year] / tonnes[BASE_YEAR]
    return {
        (region, PRODUCTS[material]): float(output[(region, PRODUCTS[material])] * ratio)
        for (region, material), ratio in ratios.items()
    }


def process_co2_per_tonne(history: pd.DataFrame, region: str, year: int) -> float:
    """Return a region's CO2 from cement's chemistry per tonne of cement: the record, then level."""
    rows = history[history["region"] == region].set_index("year")
    rate = rows[CEMENT_PROCESS_CO2] / rows[CEMENT]
    return float(rate[year] if year <= RECORD_LAST_YEAR else np.mean([rate[y] for y in PROCESS_LEVEL_YEARS]))


def process_factors(history: pd.DataFrame, year: int) -> dict[str, float]:
    """Return {region: CO2 from chemistry per tonne of cement in ``year`` over the base year's}."""
    return {
        region: process_co2_per_tonne(history, region, year) / process_co2_per_tonne(history, region, BASE_YEAR)
        for region in history["region"].unique()
    }


def process_shares(inputs: MaterialsInputs, year: int) -> dict[tuple[str, str], float]:
    """Return {(region, cement product): share of its CO2 that is chemistry} once the step has been applied.

    This is the share the crude intensity step leaves alone.
    """
    share = parameter(inputs.parameters, "cement_process_share")
    return {
        (region, PRODUCTS[CEMENT]): share * factor / (share * factor + 1.0 - share)
        for region, factor in process_factors(inputs.history, year).items()
    }


def apply_materials(
    world: pymrio.IOSystem, base: pymrio.IOSystem, inputs: MaterialsInputs, year: int
) -> pymrio.IOSystem:
    """Set each region's steel and cement output to the year's tonnes, and cement's CO2 per tonne; re-solve.

    Args:
        world: A calculated world with the earlier steps applied. Not mutated.
        base: The calculated base-year table, whose output the tonnes are measured against.
        inputs: The step's inputs.
        year: The year being built.
    """
    changed, _ = set_product_output(world, output_targets(base, inputs.tonnes, year))
    share = parameter(inputs.parameters, "cement_process_share")
    rates = {
        (region, PRODUCTS[CEMENT]): share * factor + 1.0 - share
        for region, factor in process_factors(inputs.history, year).items()
    }
    return recalculate_from_technical_coefficients(scale_emission_rates(changed, rates))
