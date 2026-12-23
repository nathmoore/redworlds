"""The emission-rate step of the baseline walk: scale the CO2 emitted per unit of output.

Each product in each region emits CO2 at a rate per unit of output (pymrio's ``S``), and
households emit at a rate per unit of their spending (``S_Y``: fuel burnt in cars and
boilers). This step multiplies those rates by a factor for each (region, product), and for
each region's households. A factor of 0.9 means the product emits 10% less for the same
output.

**It changes emission rates only.** Recipes (``A``) and final demand (``Y``) are left
alone, so output is what the other steps of the walk made it. That is what lets a later
step that models a mechanism (cement made with less clinker, cars that burn less fuel)
take over part of what this step does without anything being counted twice: the later
step's change lands in recipes or demand, this step's in rates, and the factor for that
share is set back to one.

Only the named stressor rows move; the extension's other rows (the GHG total among them)
keep their old rates until :func:`rebuild_co2_equivalent` puts the GHG row back in step.
``scale_emission_rates`` does not re-solve the system; ``apply_intensity`` does, with
``engine.io_tables.recalculate_from_final_demand``, which rebuilds ``F`` and ``F_Y`` from the
scaled rates.

**The crude intensity step** feeds this from a table of annual rates by region and sector
group (``data/baseline/intensity_rates.csv``, written by ``jobs/fit_intensity.py``): each
row gives a rate a year from its ``year`` until the next row's, and the factor for a year
is every rate compounded over the years of it that have passed. ``apply_intensity`` turns
the table into factors and applies them to a walked world.

References:
  - docs/design/baseline_walk.md — the walk this is a step of
  - docs/design/how_we_predict_the_future.md — what the crude intensity step reads and assumes
"""

from collections.abc import Mapping

import pandas as pd
import pymrio

from redworlds.engine.io_tables import (
    CO2_STRESSOR,
    GHG_EXTENSION,
    GHG_STRESSOR,
    emissions_to_tonnes,
    recalculate_from_final_demand,
)


def column_factors(columns: pd.Index, factors: Mapping[tuple[str, str], float]) -> pd.Series:
    """Return one factor per (region, product) column of ``S``: the given factor, or 1.0."""
    return pd.Series([factors.get(column, 1.0) for column in columns], index=columns, dtype=float)


def household_column_factors(columns: pd.Index, factors: Mapping[str, float]) -> pd.Series:
    """Return one factor per (region, category) column of ``S_Y``: the region's factor, or 1.0."""
    return pd.Series([factors.get(region, 1.0) for region, _ in columns], index=columns, dtype=float)


def check_factors(
    mrio: pymrio.IOSystem,
    product_factors: Mapping[tuple[str, str], float],
    household_factors: Mapping[str, float],
) -> None:
    """Raise ValueError for a negative factor, or a region or product the table does not have."""
    regions = set(mrio.get_regions())
    products = set(mrio.get_sectors())
    unknown = sorted(
        {
            f"{region} / {product}"
            for region, product in product_factors
            if region not in regions or product not in products
        }
        | {region for region in household_factors if region not in regions}
    )
    if unknown:
        raise ValueError(f"not in the table: {unknown}")
    negative = [key for key, factor in (*product_factors.items(), *household_factors.items()) if factor < 0.0]
    if negative:
        raise ValueError(f"factors must be non-negative; got negative values for {negative}")


def scale_emission_rates(
    mrio: pymrio.IOSystem,
    product_factors: Mapping[tuple[str, str], float],
    household_factors: Mapping[str, float] | None = None,
    extension: str = GHG_EXTENSION,
    stressor: str | tuple[str, ...] = CO2_STRESSOR,
) -> pymrio.IOSystem:
    """Return a copy of ``mrio`` whose emission rates for one stressor are multiplied by factors.

    Args:
        mrio: The IO system to change. Not mutated.
        product_factors: {(producing region, product): factor} on the stressor emitted per
            unit of that product's output. Pairs absent from the mapping are left alone.
        household_factors: {region: factor} on what that region's final demand emits
            directly (households' own fuel), across every final-demand category.
        extension: The satellite account. EXIOBASE: ``"impacts"``.
        stressor: The row to scale. EXIOBASE: the CO2 row.

    Returns:
        A copy in which ``S`` and ``F`` (and ``S_Y`` and ``F_Y``, where the system has them)
        carry the scaled row and agree with each other. Call
        ``recalculate_from_final_demand`` before reading footprints from it.

    Raises:
        ValueError: If a factor is negative, or names a region or product not in the table.
    """
    household_factors = household_factors or {}
    check_factors(mrio, product_factors, household_factors)
    result = mrio.copy()
    account = getattr(result, extension)
    by_column = column_factors(account.S.columns, product_factors)
    for name in ("S", "F"):
        table = getattr(account, name)
        if table is not None:
            # pymrio's test world stores some accounts as int64, which refuses a scaled float in place.
            table = table.astype(float)
            table.loc[stressor] = table.loc[stressor] * by_column
            setattr(account, name, table)
    for name in ("S_Y", "F_Y"):
        table = getattr(account, name, None)
        if table is not None:
            table = table.astype(float)
            table.loc[stressor] = table.loc[stressor] * household_column_factors(table.columns, household_factors)
            setattr(account, name, table)
    return result


def cumulative_factor(periods: pd.DataFrame, year: int) -> float:
    """Compound one cell's annual rates over the years from its first period to ``year``.

    Args:
        periods: One cell's rows: ``year`` (the first year of each period) and ``value``
            (the rate a year; -0.02 is a fall of 2% a year). A period runs to the next
            row's year; the last has no end.
        year: The year to reach.
    """
    ordered = periods.sort_values("year")
    starts = ordered["year"].tolist()
    ends = [*starts[1:], None]
    factor = 1.0
    for start, end, rate in zip(starts, ends, ordered["value"], strict=True):
        last = year if end is None else min(year, end)
        factor *= (1.0 + rate) ** max(0, last - start)
    return factor


def group_factors(rates: pd.DataFrame, year: int) -> dict[tuple[str, str], float]:
    """Return {(region, group): factor on CO2 per unit of output in ``year`` against the first year}.

    Args:
        rates: Rate rows with ``region``, ``variable`` (the group), ``year`` and ``value``.
        year: The year being built.

    Raises:
        ValueError: If ``year`` is before the first period.
    """
    if year < rates["year"].min():
        raise ValueError(f"the rates start in {rates['year'].min()}; got {year}")
    factors: dict[tuple[str, str], float] = {}
    for _, cell in rates.groupby(["region", "variable"]):
        key = (str(cell["region"].iloc[0]), str(cell["variable"].iloc[0]))
        factors[key] = cumulative_factor(cell, year)
    return factors


def intensity_factors(
    rates: pd.DataFrame, year: int, product_groups: Mapping[str, str], household_group: str
) -> tuple[dict[tuple[str, str], float], dict[str, float]]:
    """Turn a table of rates by region and group into the step's factors for one year.

    Args:
        rates: Rate rows, as for :func:`group_factors`.
        year: The year being built.
        product_groups: {product: group}. Products whose group has no rates are left out.
        household_group: The group households' own fuel follows.

    Returns:
        {(region, product): factor}, and {region: factor} for households' own fuel.
    """
    products: dict[tuple[str, str], float] = {}
    households: dict[str, float] = {}
    for (region, group), factor in group_factors(rates, year).items():
        for product, product_group in product_groups.items():
            if product_group == group:
                products[(region, product)] = factor
        if group == household_group:
            households[region] = factor
    return products, households


def apply_intensity(
    world: pymrio.IOSystem,
    rates: pd.DataFrame,
    year: int,
    product_groups: Mapping[str, str],
    household_group: str,
    extension: str = GHG_EXTENSION,
    stressor: str | tuple[str, ...] = CO2_STRESSOR,
    untouched_shares: Mapping[tuple[str, str], float] | None = None,
    untouched_part: tuple[str, str] | None = None,
) -> pymrio.IOSystem:
    """Apply the crude intensity step to a walked, calculated world, and re-solve it.

    Emission rates change and output does not, so the cheap recalculation from final
    demand is enough.

    Args:
        world: A calculated world with every other step applied. Not mutated.
        rates: Rate rows, as for :func:`group_factors`.
        year: The year being built.
        product_groups: {product: group}.
        household_group: The group households' own fuel follows.
        extension: The satellite account. EXIOBASE: ``"impacts"``.
        stressor: The row to scale. EXIOBASE: the CO2 row.
        untouched_shares: {(region, product): share of its CO2 the rates do not reach},
            because another step sets it (cement's chemistry). Only the rest is scaled.
        untouched_part: (extension, row) of CO2 the rates do not reach at all, in industries or
            households, because another step sets it (road transport).
    """
    products, households = intensity_factors(rates, year, product_groups, household_group)
    for cell, share in (untouched_shares or {}).items():
        products[cell] = share + (1.0 - share) * products.get(cell, 1.0)
    if untouched_part is not None:
        world = add_part(world, untouched_part, -1.0, extension, stressor)
    scaled = scale_emission_rates(world, products, households, extension, stressor)
    if untouched_part is not None:
        scaled = add_part(scaled, untouched_part, 1.0, extension, stressor)
    return recalculate_from_final_demand(scaled)


def add_part(
    mrio: pymrio.IOSystem,
    part: tuple[str, str],
    times: float,
    extension: str = GHG_EXTENSION,
    stressor: str | tuple[str, ...] = CO2_STRESSOR,
) -> pymrio.IOSystem:
    """Add ``times`` one account's row to a stressor row: -1 takes a part out of the total, 1 puts it back.

    Args:
        mrio: The IO system. Not mutated.
        part: (extension, row) of an account that holds part of the stressor, in its unit.
        times: How many times to add it.
        extension: The account of the total. EXIOBASE: ``"impacts"``.
        stressor: The total's row. EXIOBASE: the CO2 row.
    """
    result = mrio.copy()
    total, held = getattr(result, extension), getattr(result, part[0])
    for name in ("S", "F", "S_Y", "F_Y"):
        table, part_table = getattr(total, name, None), getattr(held, name, None)
        if table is not None and part_table is not None:
            table = table.astype(float)
            table.loc[stressor] = table.loc[stressor] + times * part_table.loc[part[1]]
            setattr(total, name, table)
    return result


def scale_part(
    mrio: pymrio.IOSystem,
    part: tuple[str, str],
    region_factors: Mapping[str, float],
    extension: str = GHG_EXTENSION,
    stressor: str | tuple[str, ...] = CO2_STRESSOR,
) -> pymrio.IOSystem:
    """Multiply a part of a stressor by one factor per region, in its own account and in the total.

    Industries and households of a region take the same factor. Regions not named are left
    alone. Call ``recalculate_from_final_demand`` before reading footprints from the result.
    """
    without = add_part(mrio, part, -1.0, extension, stressor)
    products = {
        (region, product): factor for region, factor in region_factors.items() for product in mrio.get_sectors()
    }
    scaled = scale_emission_rates(without, products, region_factors, part[0], part[1])
    return add_part(scaled, part, 1.0, extension, stressor)


def rebuild_co2_equivalent(
    world: pymrio.IOSystem,
    base: pymrio.IOSystem,
    still_needed: Mapping[tuple[str, str], float] | None = None,
    extension: str = GHG_EXTENSION,
    co2e_stressor: str | tuple[str, ...] = GHG_STRESSOR,
    co2_stressor: str | tuple[str, ...] = CO2_STRESSOR,
) -> pymrio.IOSystem:
    """Return a walked world whose CO2-equivalent row agrees with its CO2 row, re-solved.

    The walk moves CO2 rates and leaves the CO2-equivalent row at its base-year rates. Here that row
    becomes the walked CO2 plus everything in it that is not CO2 (methane, nitrous oxide and
    the F-gases), which stays at its base-year rate per unit of output. The two rows may be
    in different units: EXIOBASE's CO2-equivalent is in kg and its CO2 in Gg.

    A product whose recipe the walk replaced (wind and solar) has a CO2-equivalent rate of zero
    already, and its other gases stay at zero.

    Args:
        world: A calculated, walked world. Not mutated.
        base: The calculated base-year table the walk started from, with the same labels.
        still_needed: {(region, fuel product): share of its output still needed}, for fuel that
            is bought in the table and burnt by nobody (``jobs/fuel_supply.py``). A well that
            is not pumped leaks no methane.
        extension: The satellite account. EXIOBASE: ``"impacts"``.
        co2e_stressor: The row to rebuild.
        co2_stressor: The row the walk moved.
    """
    result = world.copy()
    now, then = getattr(result, extension), getattr(base, extension)
    per_co2_unit = emissions_to_tonnes(world, 1.0, extension, co2_stressor) / emissions_to_tonnes(
        world, 1.0, extension, co2e_stressor
    )
    for name in ("S", "S_Y"):
        rates = getattr(now, name).astype(float)
        other_gases = (rates.loc[co2e_stressor] - getattr(then, name).loc[co2_stressor] * per_co2_unit).clip(lower=0.0)
        if name == "S":
            other_gases = other_gases * column_factors(other_gases.index, still_needed or {})
        rates.loc[co2e_stressor] = rates.loc[co2_stressor] * per_co2_unit + other_gases
        setattr(now, name, rates)
    return recalculate_from_final_demand(result)
