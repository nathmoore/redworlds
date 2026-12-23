"""The crude intensity step: one rate a year on what no other step of the walk sets.

A placeholder (plan 03, task 5) that has shrunk as steps were built. Three things are left to it, each a change in
CO2 for the same output, region by region, in emission rates only (``engine/emission_rates.py``):

  - **Steel, and cement's fuel, per tonne.** The materials step sets the tonnes. To 2025 the rate is the
    world's measured change in CO2 per tonne, 2011-2019. After it, the fall in industry's energy per
    tonne or unit of value in the IEA's Current Policies Scenario: 1.2% a year (IEA WEO 2026, p. 148),
    carried to 2050, and half of that after. Cement's chemistry is out of reach of any rate.
  - **Fuel supply:** refineries, coke ovens, mines and gas networks. The step first cuts them to the fuel still
    burnt (``jobs/fuel_supply.py``). The rate is what that leaves to explain, fitted for each region:
    ``rate = ((record 2019 / record 2011) / (walk 2019 / walk 2011)) ** (1/8) - 1``, carried to 2025 and
    tested on 2023. After 2025 it is zero: a unit of fuel takes what it takes now.

**The fitted rates depend on the other steps.** They must be re-fitted whenever a step or its inputs change
before 2019.

**Cells where the fit is not meaningful** — a group with almost nothing in a region, or a
ratio implying a change beyond ``MAX_RATE`` a year — take the world rate of their group,
fitted the same way on the regions summed, and the ledger row says so.

This job fits and writes the table. The step itself is ``jobs.walk_baseline.apply_crude_step``.

Run with ``just fit-intensity``. It fits, writes ``data/baseline/intensity_rates.csv``, and
prints the rates, the test on 2023, and world CO2 to 2100 with the step on.

References:
  - docs/plans/03-baseline-walk.md — tasks 5, 18 and 19
  - docs/design/how_we_predict_the_future.md — what the step reads and assumes
"""

from collections.abc import Mapping

import pandas as pd
import pymrio

from redworlds.jobs.electricity_forward import forward_rule, load_forward_ledger
from redworlds.jobs.hindcast_sectors import compare, model_co2_by_group, observed_co2_by_group
from redworlds.jobs.prepare_electricity import write_with_header
from redworlds.jobs.prepare_materials import CEMENT, MINERALS_FUEL_CO2, STEEL, STEEL_CO2
from redworlds.jobs.prepare_sector_co2 import FUEL_SUPPLY, load_sector_co2
from redworlds.jobs.sector_groups import (
    CEMENT_RATE,
    CRUDE_INTENSITY,
    INTENSITY_RATES,
    POWER,
    STEEL_RATE,
    load_sector_concordance,
)
from redworlds.jobs.walk_baseline import (
    BASE_YEAR,
    STEPS,
    apply_crude_step,
    load_walk_base,
    load_walk_inputs,
    materials_inputs,
    production_co2_gt,
    walk_to,
    with_forward_electricity,
)

STEP: str = CRUDE_INTENSITY

FIT_LAST_YEAR: int = 2019
TEST_YEAR: int = 2023
# The fitted rate carries each cell from the base year to here; the published rates after.
FITTED_UNTIL: int = 2025
# IEA WEO 2026, chapter 3, p. 148: in the Current Policies Scenario industry's energy per tonne of material, or per
# unit of value added, falls 1.2% a year to 2035.
TONNE_RATE_AHEAD: float = -0.012
# Plan 03's fallback for a lever with no mechanism: half the rate before 2050.
TONNE_RATE_AFTER_2050: float = TONNE_RATE_AHEAD / 2.0
FUEL_SUPPLY_RATE_AHEAD: float = 0.0

# The group fitted here, and every group with rows: it, and the two whose CO2 per tonne is measured.
FITTED_GROUPS: tuple[str, ...] = (FUEL_SUPPLY,)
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
TONNE_SOURCE_AHEAD: str = (
    "IEA WEO 2026 ch. 3 p. 148: CPS industrial energy per tonne or value added, -1.2%/yr to 2035; carried to 2050"
)
HALF_RATE_SOURCE: str = "Half the rate before 2050: plan 03's fallback for a lever with no mechanism (R17)"
UNCHANGED_SOURCE: str = "None: a unit of fuel takes what it takes in 2025. The fuel still burnt sets how much is made"
TONNE_SOURCE: str = (
    "World CO2 per tonne 2011-2019 (data/baseline/material_history.csv: CEDS v_2025_03_18 over tonnes); "
    "one rate for every region; carried to 2025"
)
WORLD_RATE_NOTE: str = "Not fitted ({reason}): takes the world rate for the group"

RATES_HEADER: str = """\
Annual rate of change in CO2 emitted per unit of output, by game region: the crude intensity step of
the baseline walk, for what no other step sets (plan 03, tasks 5, 18 and 19). value is a fraction a year
(-0.02: 2% less a year). year is the first year of the period the rate applies to; a period runs
to the next row's year.
Fuel supply, 2011-2025 (tier committed): fitted so that the walk's CO2 from making and delivering fuel, once
cut to the fuel still burnt, changes from 2011 to 2019 as the record does (data/baseline/sector_co2.csv,
from CEDS v_2025_03_18, Hoesly, Smith et al. 2025, CC BY 4.0). The walk itself rests on
EXIOBASE 3.8.2, the World Bank and Ember, all open. These rates depend on the other steps of
the walk and their inputs: re-fit them whenever either changes. A cell where the fit is not
meaningful takes its group's world rate, and its source says so. After 2025: no change.
Steel, and Cement, fuel, 2011-2025 (tier committed): the world's CO2 per tonne, 2011-2019, for every region
(data/baseline/material_history.csv). The materials step sets the tonnes, and cement's chemistry
is not in its rate. 2025-2050 (tier read off): IEA (2026), World Energy Outlook 2026, chapter 3, p. 148, CC BY 4.0:
industry's energy per tonne of material or unit of value added falls 1.2% a year to 2035 in the
Current Policies Scenario; carried on to 2050. After 2050: half of it.
Every other group has a step of its own.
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
) -> pd.DataFrame:
    """Fit one rate per region and group; cells where a fit is not meaningful take the group's world rate.

    Args:
        model_start: The walk's CO2 in Gt by (region, group) in ``start_year``.
        model_end: The same, in ``end_year``, with everything but these rates applied.
        observed: The record in Gt by (region, group), one column per year.
        start_year: First year of the fit.
        end_year: Last year of the fit.
        groups: The groups to fit.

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
    """Shape the rates to 2025 and those after them as ledger rows."""
    rows = []
    for region, group, rate, note in zip(
        fitted["region"], fitted["group"], fitted["rate"], fitted["note"], strict=True
    ):
        rows.append(ledger_row(region, BASE_YEAR, group, float(rate), "committed", note or FITTED_SOURCE))
        if group in FITTED_GROUPS:
            rows.append(ledger_row(region, FITTED_UNTIL, group, FUEL_SUPPLY_RATE_AHEAD, "committed", UNCHANGED_SOURCE))
        else:
            rows.append(ledger_row(region, FITTED_UNTIL, group, TONNE_RATE_AHEAD, "read off", TONNE_SOURCE_AHEAD))
            rows.append(ledger_row(region, 2050, group, TONNE_RATE_AFTER_2050, "read off", HALF_RATE_SOURCE))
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
    base = load_walk_base()
    inputs = load_walk_inputs()
    product_sector = load_sector_concordance()
    record = load_sector_co2()
    pd.set_option("display.width", 220)

    observed = observed_co2_by_group(record, (BASE_YEAR, FIT_LAST_YEAR))
    by_tonne = tonne_rate_rows(tonne_rates(materials_inputs(inputs).history), list(base.get_regions()))
    # Fuel supply is fitted on what the steel and cement rates, and the fuel still burnt, leave it.
    fit_world = walk_to(base, FIT_LAST_YEAR, inputs, other_steps())
    fit_world = apply_crude_step(fit_world, base, rate_rows(by_tonne), FIT_LAST_YEAR, inputs, other_steps())
    fitted = fit_rates(
        model_co2_by_group(base, product_sector),
        model_co2_by_group(fit_world, product_sector),
        observed,
    )
    fitted = pd.concat([fitted, by_tonne], ignore_index=True)
    rates = rate_rows(fitted)
    write_with_header(rates, INTENSITY_RATES, RATES_HEADER)
    print(f"Wrote {INTENSITY_RATES} ({len(rates)} rows); steps fitted against: {list(other_steps())}\n")
    print_rates(fitted)

    test_world = walk_to(base, TEST_YEAR, inputs, other_steps())
    test_on = apply_crude_step(test_world, base, rates, TEST_YEAR, inputs, other_steps())
    print_test(base, test_world, test_on, record, product_sector)

    rule = forward_rule(load_forward_ledger())
    ahead = with_forward_electricity(inputs, rule)
    print(f"\nWorld CO2 with the step on, default GDP path, electricity forward ({rule.case} case), Gt:")
    totals: dict[int, float] = {}
    for year in (2025, 2030, 2050, 2100):
        world_off = walk_to(base, year, ahead, other_steps())
        off = sum(production_co2_gt(world_off).values())
        world_on = apply_crude_step(world_off, base, rates, year, ahead, other_steps())
        totals[year] = sum(production_co2_gt(world_on).values())
        power = model_co2_by_group(world_on, product_sector).xs(POWER, level="sector").sum()
        print(f"  {year}: {totals[year]:.1f}, of which power and heat {power:.1f} (step off: {off:.1f})")
    gdp_ratio = world_gdp(inputs.economy, 2100) / world_gdp(inputs.economy, 2050)
    rate = ((totals[2100] / totals[2050]) / gdp_ratio) ** (1.0 / 50.0) - 1.0
    print(f"World CO2 per unit of GDP, 2050-2100: {rate:+.2%} a year (R17's band: -1.4% to -1.85%)")


if __name__ == "__main__":
    main()
