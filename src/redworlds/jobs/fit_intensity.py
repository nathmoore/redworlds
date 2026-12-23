"""The crude intensity step: one rate of fall in CO2 per unit of output, by sector group and region.

A placeholder (plan 03, task 5) standing in for every step of the walk not yet built:
cleaner industry, more efficient vehicles and buildings, fuel switching. It does one thing:
it scales the CO2 each sector group emits per unit of output, region by region, at an
annual rate. It changes emission rates only (``engine/emission_rates.py``), never recipes or
final demand, so a later step can take over part of it without anything being counted twice.

**The rates.** Four periods, each with one rate a year:

  - 2011-2025, fitted. For each region and group, the rate that brings the walk's CO2 for
    the group, with the other steps applied, from its 2011 value to the record's change
    over 2011-2019 (``data/baseline/sector_co2.csv``, from CEDS):
    ``rate = ((record 2019 / record 2011) / (walk 2019 / walk 2011)) ** (1/8) - 1``.
    It is then tested on the years after, to 2023, without being re-fitted.
  - 2025-2035 and 2035-2050, the IEA Current Policies Scenario's fall in end-use energy
    per unit of GDP: 1.6% and 1.4% a year (IEA WEO 2025, §3.3, p. 125), for every group
    and region alike.
  - From 2050, half the 2035-2050 rate (0.7% a year): the plan's fallback for a lever with
    no mechanism.

Power and heat is not fitted and has no rows: it belongs to the electricity steps.
**Steel and cement have rates of their own.** The materials step makes them by tonnes, so what
is left to say is CO2 per tonne, and that is measured: the world's, 2011-2019, for every region.
Industry's rate is then fitted on the rest of industry, so that the two together make the
record's change. Cement's chemistry is out of reach of any rate: the materials step sets it
(``jobs/materials.py``).

Households' own fuel follows *transport, buildings and households*, as in the sector check
(``jobs/hindcast_sectors.py``), which pairs it with the record's road transport and
buildings.

**The fitted rates depend on the other steps.** They measure what the record did that the
walk's other steps do not, so they must be re-fitted whenever a step or its inputs change.

**Cells where the fit is not meaningful** — a group with almost nothing in a region, or a
ratio implying a change beyond ``MAX_RATE`` a year — take the world rate of their group,
fitted the same way on the regions summed, and the ledger row says so.

This job fits and writes the table. The step itself, which turns the table into factors for
a year and applies them to a walked world, is ``engine.emission_rates.apply_intensity``;
the table is loaded by ``jobs.sector_groups.load_intensity_rates``.

Run with ``just fit-intensity``. It fits, writes ``data/baseline/intensity_rates.csv``, and
prints the rates, the test on 2023, and world CO2 to 2100 with the step on.

References:
  - docs/plans/03-baseline-walk.md — task 5
  - docs/design/how_we_predict_the_future.md — what the step reads and assumes
"""

from collections.abc import Mapping
from pathlib import Path

import pandas as pd
import pymrio

from redworlds.config import load_config
from redworlds.engine.emission_rates import apply_intensity
from redworlds.engine.io_tables import CO2_STRESSOR, GHG_EXTENSION
from redworlds.jobs.build_baseline import WALK_BASE_NAME
from redworlds.jobs.electricity_forward import RECORD_LAST_YEAR, forward_rule, load_forward_ledger
from redworlds.jobs.hindcast_sectors import compare, model_co2_by_group, observed_co2_by_group
from redworlds.jobs.prepare_electricity import write_with_header
from redworlds.jobs.prepare_materials import CEMENT, MINERALS_FUEL_CO2, STEEL, STEEL_CO2
from redworlds.jobs.prepare_sector_co2 import AGRICULTURE, FUEL_SUPPLY, WASTE, load_sector_co2
from redworlds.jobs.sector_groups import (
    CEMENT_RATE,
    CRUDE_INTENSITY,
    END_USE,
    GT_PER_GG,
    HOUSEHOLD_GROUP,
    INDUSTRY,
    INTENSITY_RATES,
    POWER,
    STEEL_RATE,
    TONNE_RATES,
    load_sector_concordance,
    product_groups,
)
from redworlds.jobs.walk_baseline import (
    BASE_YEAR,
    STEPS,
    WalkInputs,
    held_use_factors,
    load_walk_inputs,
    production_co2_gt,
    untouched_shares,
    use_factors_for,
    walk_to,
    with_forward_electricity,
)

STEP: str = CRUDE_INTENSITY

FIT_LAST_YEAR: int = 2019
TEST_YEAR: int = 2023
# The fitted rate carries each cell from the base year to here; the published rates after.
FITTED_UNTIL: int = 2025
# IEA WEO 2025, §3.3, p. 125: Current Policies Scenario, end-use energy intensity (final
# consumption excluding traditional biomass, per unit of GDP), average annual change.
IEA_RATE_TO_2035: float = -0.016
IEA_RATE_2035_TO_2050: float = -0.014
# Plan 03's fallback for a lever with no mechanism: half the rate before 2050.
RATE_AFTER_2050: float = IEA_RATE_2035_TO_2050 / 2.0

# The groups the step governs: every comparison group but power and heat.
FITTED_GROUPS: tuple[str, ...] = (INDUSTRY, FUEL_SUPPLY, END_USE, AGRICULTURE, WASTE)
# Every group with rows: the fitted ones, and the two whose CO2 per tonne is measured.
RATE_GROUPS: tuple[str, ...] = (*FITTED_GROUPS, STEEL_RATE, CEMENT_RATE)
# A fit is not meaningful beyond these: the plain treatment is the group's world rate.
MAX_RATE: float = 0.10
MIN_GROUP_GT: float = 0.005

STATUS: str = "placeholder"
KIND: str = "background"
UNIT: str = "fraction a year"
LICENCE: str = "CC BY 4.0"
FITTED_SOURCE: str = (
    "Fitted: walk's group CO2 (other steps on) to the record's change 2011-2019 "
    "(CEDS v_2025_03_18 via data/baseline/sector_co2.csv); carried to 2025"
)
IEA_SOURCE_TO_2035: str = "IEA WEO 2025 §3.3 p. 125: CPS end-use energy per unit of GDP, -1.6%/yr to 2035"
IEA_SOURCE_TO_2050: str = "IEA WEO 2025 §3.3 p. 125: CPS end-use energy per unit of GDP, -1.4%/yr 2035-2050"
HALF_RATE_SOURCE: str = "Half the IEA's 2035-2050 rate: plan 03's fallback for a lever with no mechanism (R17)"
TONNE_SOURCE: str = (
    "World CO2 per tonne 2011-2019 (data/baseline/material_history.csv: CEDS v_2025_03_18 over tonnes); "
    "one rate for every region; carried to 2025"
)
WORLD_RATE_NOTE: str = "Not fitted ({reason}): takes the world rate for the group"

RATES_HEADER: str = """\
Annual rate of change in CO2 emitted per unit of output, by game region and sector group:
the crude intensity step of the baseline walk, a placeholder standing in for every step not
yet built (plan 03, task 5). value is a fraction a year (-0.02: CO2 per unit of output falls
2% a year). year is the first year of the period the rate applies to; a period runs to the
next row's year (2011-2025, 2025-2035, 2035-2050, 2050 on). Power and heat has no rows: the
electricity steps govern it. Households' own fuel follows "Transport, buildings and households".
2011-2025 (tier committed): fitted so that the walk's CO2 for each group, with the other
steps applied, changes from 2011 to 2019 as the record does (data/baseline/sector_co2.csv,
from CEDS v_2025_03_18, Hoesly, Smith et al. 2025, CC BY 4.0). The walk itself rests on
EXIOBASE 3.8.2, the World Bank and Ember, all open. These rates depend on the other steps of
the walk and their inputs: re-fit them whenever either changes. A cell where the fit is not
meaningful takes its group's world rate, and its source says so.
Steel, and Cement, fuel (tier committed): the world's CO2 per tonne, 2011-2019, for every region
(data/baseline/material_history.csv). The materials step sets the tonnes, and cement's chemistry
is not in its rate. Industry is the rest of industry.
2025-2050 (tier read off): IEA (2025), World Energy Outlook 2025, §3.3, p. 125, CC BY 4.0:
in the Current Policies Scenario end-use energy per unit of GDP falls 1.6% a year to 2035
and 1.4% a year from 2035 to 2050. Every group and region takes it alike.
From 2050 (tier read off): half the 2035-2050 rate, the fallback for a lever with no mechanism.
Energy per unit of GDP is not CO2 per unit of output: these rates leave out fuel switching
within industry, buildings and transport, so after 2025 they lean high on CO2.
Written by redworlds.jobs.fit_intensity. Do not edit by hand; re-run the job."""


def fitted_rate(record_start: float, record_end: float, model_start: float, model_end: float, years: int) -> float:
    """The annual rate that turns the model's change over ``years`` into the record's."""
    return ((record_end / record_start) / (model_end / model_start)) ** (1.0 / years) - 1.0


def unfit_reason(record_start: float, record_end: float, model_start: float, model_end: float, years: int) -> str:
    """Why a fit is not meaningful for these figures, or an empty string if it is."""
    if min(record_start, record_end, model_start, model_end) < MIN_GROUP_GT:
        return f"under {MIN_GROUP_GT * 1e3:.0f} Mt on one side"
    rate = fitted_rate(record_start, record_end, model_start, model_end, years)
    if abs(rate) > MAX_RATE:
        return f"fit implies {rate:+.1%} a year"
    return ""


def fit_rates(
    model_start: pd.Series,
    model_end: pd.Series,
    observed: pd.DataFrame,
    start_year: int = BASE_YEAR,
    end_year: int = FIT_LAST_YEAR,
    groups: tuple[str, ...] = FITTED_GROUPS,
    set_before: pd.Series | None = None,
    set_after: pd.Series | None = None,
) -> pd.DataFrame:
    """Fit one rate per region and group; cells where a fit is not meaningful take the group's world rate.

    Args:
        model_start: The walk's CO2 in Gt by (region, group) in ``start_year``.
        model_end: The same, in ``end_year``, with the other steps applied.
        observed: The record in Gt by (region, group), one column per year.
        start_year: First year of the fit.
        end_year: Last year of the fit.
        groups: The groups to fit.
        set_before: The part of ``model_end`` whose own rate is measured elsewhere (steel and
            cement), by (region, group), as it stands before that rate is applied.
        set_after: The same, after it. Given both, the group's rate is fitted on the rest of the
            group, so that the two together make the record's change.

    Returns:
        One row per region and group: ``region``, ``group``, ``rate`` and ``note`` (empty
        where the cell's own fit is used, else why it was not).
    """
    years = end_year - start_year
    figures = pd.DataFrame(
        {
            "record_start": observed[start_year],
            "record_end": observed[end_year],
            "model_start": model_start,
            "model_end": model_end,
        }
    ).dropna()
    figures = figures[figures.index.get_level_values(1).isin(groups)]
    if set_before is not None and set_after is not None:
        # The record's end figure less what the set part makes of it, at the record's own scale.
        scale = figures["record_start"] / figures["model_start"]
        figures["record_end"] -= set_after.reindex(figures.index).fillna(0.0) * scale
        figures["model_end"] -= set_before.reindex(figures.index).fillna(0.0)
    world = figures.groupby(level=1).sum()
    rows = []
    for (region, group), cell in figures.iterrows():
        reason = unfit_reason(*cell, years=years)
        source = world.loc[group] if reason else cell
        note = WORLD_RATE_NOTE.format(reason=reason) if reason else ""
        rows.append({"region": region, "group": group, "rate": fitted_rate(*source, years=years), "note": note})
    return pd.DataFrame(rows)


def ledger_row(region: str, year: int, group: str, rate: float, tier: str, source: str) -> dict:
    """One row of the rates ledger."""
    return {
        "step": STEP,
        "region": region,
        "year": year,
        "variable": group,
        "value": round(rate, 5),
        "unit": UNIT,
        "status": STATUS,
        "kind": KIND,
        "tier": tier,
        "source": source,
        "licence": LICENCE,
    }


def rate_rows(fitted: pd.DataFrame) -> pd.DataFrame:
    """Shape the fitted rates and the published rates after them as ledger rows."""
    rows = []
    for region, group, rate, note in zip(
        fitted["region"], fitted["group"], fitted["rate"], fitted["note"], strict=True
    ):
        rows.append(ledger_row(region, BASE_YEAR, group, float(rate), "committed", note or FITTED_SOURCE))
        rows.append(ledger_row(region, FITTED_UNTIL, group, IEA_RATE_TO_2035, "read off", IEA_SOURCE_TO_2035))
        rows.append(ledger_row(region, 2035, group, IEA_RATE_2035_TO_2050, "read off", IEA_SOURCE_TO_2050))
        rows.append(ledger_row(region, 2050, group, RATE_AFTER_2050, "read off", HALF_RATE_SOURCE))
    return pd.DataFrame(rows).sort_values(["region", "variable", "year"]).reset_index(drop=True)


def other_steps(steps: tuple[str, ...] = STEPS) -> tuple[str, ...]:
    """The walk's steps without this one: what the rates are fitted against."""
    return tuple(step for step in steps if step != STEP)


def tonne_rate_rows(rates: Mapping[str, float], regions: list[str]) -> pd.DataFrame:
    """Shape the per-tonne rates as fitted rates: every region takes the world's."""
    return pd.DataFrame(
        [
            {"region": region, "group": group, "rate": rate, "note": TONNE_SOURCE}
            for region in regions
            for group, rate in rates.items()
        ]
    )


def with_rates(world: pymrio.IOSystem, rates: pd.DataFrame, year: int, inputs: WalkInputs) -> pymrio.IOSystem:
    """Apply freshly fitted rates to a world walked without this step, as the walk itself does."""
    return apply_intensity(
        world,
        rates,
        year,
        inputs.product_groups,
        HOUSEHOLD_GROUP,
        untouched_shares=untouched_shares(inputs, other_steps(), year),
    )


def tonne_rates(history: pd.DataFrame, start_year: int = BASE_YEAR, end_year: int = FIT_LAST_YEAR) -> dict[str, float]:
    """Return the measured yearly change in CO2 per tonne of steel, and of cement's fuel, for the world.

    One rate for the world: by region the record's CO2 and tonnes come from different sources
    and their ratio jumps from year to year. Cement's fuel is read from the fuel of cement,
    glass, brick and lime together, the finest the record gives.
    """
    world = history.groupby("year")[[STEEL, STEEL_CO2, CEMENT, MINERALS_FUEL_CO2]].sum()
    per_tonne = pd.DataFrame(
        {STEEL_RATE: world[STEEL_CO2] / world[STEEL], CEMENT_RATE: world[MINERALS_FUEL_CO2] / world[CEMENT]}
    )
    change = (per_tonne.loc[end_year] / per_tonne.loc[start_year]) ** (1.0 / (end_year - start_year)) - 1.0
    return {str(group): float(rate) for group, rate in change.items()}


def tonne_co2_gt(world: pymrio.IOSystem, groups: Mapping[str, str]) -> pd.Series:
    """Return the CO2 in Gt of the two products made by tonnes, by region and the group they are checked in."""
    emitted = getattr(world, GHG_EXTENSION).F.loc[CO2_STRESSOR] * GT_PER_GG
    made = emitted[emitted.index.get_level_values(1).isin(list(TONNE_RATES))]
    return made.groupby([made.index.get_level_values(0), made.index.get_level_values(1).map(groups)]).sum()


def world_gdp(economy: pd.DataFrame, year: int) -> float:
    """World real GDP in ``year``: the regions summed."""
    rows = economy[(economy["variable"] == "GDP") & (economy["year"] == year)]
    return float(rows["value"].sum())


def print_rates(fitted: pd.DataFrame) -> None:
    """Print the fitted rates as a region-by-group table in % a year, and the cells not fitted."""
    table = fitted.pivot(index="region", columns="group", values="rate")[list(RATE_GROUPS)] * 100.0
    print(f"Fitted rates, {BASE_YEAR}-{FIT_LAST_YEAR}, % a year (carried to {FITTED_UNTIL}):")
    print(table.round(2).to_string())
    unfit = fitted[(fitted["note"] != "") & (fitted["note"] != TONNE_SOURCE)]
    print("\nCells not fitted on their own figures:" if len(unfit) else "\nEvery cell fitted on its own figures.")
    for cell in unfit.itertuples():
        print(f"  {cell.region} / {cell.group}: {cell.note}")


def print_test(
    base: pymrio.IOSystem,
    world_off: pymrio.IOSystem,
    world_on: pymrio.IOSystem,
    record: pd.DataFrame,
    product_sector: dict[str, str],
) -> None:
    """Print the walk against the record for the test year: world, groups, regions."""
    observed = observed_co2_by_group(record, (BASE_YEAR, TEST_YEAR))
    base_groups = model_co2_by_group(base, product_sector)
    columns = ["model_base_gt", "model_gt", "observed_base_gt", "observed_gt", "excess_gt"]
    record_world = record.groupby("year")["co2_mt"].sum() * 1e-3
    print(f"\nTest on {TEST_YEAR} (not fitted on). World CO2, Gt, all sectors, change since {BASE_YEAR}:")
    for label, world in (("step off", world_off), ("step on", world_on)):
        total = sum(production_co2_gt(world).values())
        change = total / sum(production_co2_gt(base).values()) - 1.0
        print(f"  walk, {label}: {total:.2f} Gt ({change:+.1%})")
    print(f"  record: {record_world[TEST_YEAR]:.2f} Gt ({record_world[TEST_YEAR] / record_world[BASE_YEAR] - 1:+.1%})")
    table = compare(base_groups, model_co2_by_group(world_on, product_sector), observed, TEST_YEAR)
    print("\nBy group, step on, all regions (excess: walk above the record's change):")
    by_group = table.groupby("sector")[columns].sum()
    by_group["model_change"] = by_group["model_gt"] / by_group["model_base_gt"] - 1.0
    by_group["observed_change"] = by_group["observed_gt"] / by_group["observed_base_gt"] - 1.0
    print(by_group.round(3).to_string())
    by_region = table.groupby("region")[columns].sum()
    by_region["model_change"] = by_region["model_gt"] / by_region["model_base_gt"] - 1.0
    by_region["observed_change"] = by_region["observed_gt"] / by_region["observed_base_gt"] - 1.0
    print("\nBy region, step on, all groups:")
    print(by_region.round(3).to_string())
    print("\nLargest cells, step on, by excess:")
    worst = table.reindex(table["excess_gt"].abs().sort_values(ascending=False).index).head(8)
    print(worst[["region", "sector", "model_change", "observed_change", "excess_gt"]].round(3).to_string(index=False))


def main() -> None:
    """Fit the rates, write the ledger, and print the fit, the test on 2023 and the path to 2100."""
    base = pymrio.load_all(Path(load_config()["data"]["worlds_path"]) / WALK_BASE_NAME)
    inputs = load_walk_inputs()
    product_sector = load_sector_concordance()
    groups = product_groups(product_sector)
    record = load_sector_co2()
    pd.set_option("display.width", 220)

    observed = observed_co2_by_group(record, (BASE_YEAR, FIT_LAST_YEAR))
    fit_world = walk_to(base, FIT_LAST_YEAR, inputs, other_steps())
    assert inputs.materials is not None
    by_tonne = tonne_rate_rows(tonne_rates(inputs.materials.history), list(base.get_regions()))
    fitted = fit_rates(
        model_co2_by_group(base, product_sector),
        model_co2_by_group(fit_world, product_sector),
        observed,
        set_before=tonne_co2_gt(fit_world, groups),
        set_after=tonne_co2_gt(with_rates(fit_world, rate_rows(by_tonne), FIT_LAST_YEAR, inputs), groups),
    )
    fitted = pd.concat([fitted, by_tonne], ignore_index=True)
    rates = rate_rows(fitted)
    write_with_header(rates, INTENSITY_RATES, RATES_HEADER)
    print(f"Wrote {INTENSITY_RATES} ({len(rates)} rows); steps fitted against: {list(other_steps())}\n")
    print_rates(fitted)

    test_world = walk_to(base, TEST_YEAR, inputs, other_steps())
    print_test(base, test_world, with_rates(test_world, rates, TEST_YEAR, inputs), record, product_sector)

    rule = forward_rule(load_forward_ledger())
    factors_2025 = held_use_factors(base, RECORD_LAST_YEAR, inputs, other_steps())
    ahead = with_forward_electricity(inputs, rule, factors_2025)
    print(f"\nWorld CO2 with the step on, default GDP path, electricity forward ({rule.case} case), Gt:")
    totals: dict[int, float] = {}
    for year in (2025, 2030, 2050, 2100):
        factors = use_factors_for(year, ahead.held, rule, factors_2025)
        world_off = walk_to(base, year, ahead, other_steps(), use_factors=factors)
        off = sum(production_co2_gt(world_off).values())
        world_on = with_rates(world_off, rates, year, ahead)
        totals[year] = sum(production_co2_gt(world_on).values())
        power = model_co2_by_group(world_on, product_sector).xs(POWER, level="sector").sum()
        print(f"  {year}: {totals[year]:.1f}, of which power and heat {power:.1f} (step off: {off:.1f})")
    gdp_ratio = world_gdp(inputs.economy, 2100) / world_gdp(inputs.economy, 2050)
    rate = ((totals[2100] / totals[2050]) / gdp_ratio) ** (1.0 / 50.0) - 1.0
    print(f"World CO2 per unit of GDP, 2050-2100: {rate:+.2%} a year (R17's band: -1.4% to -1.85%)")


if __name__ == "__main__":
    main()
