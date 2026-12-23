"""Report: the electricity steps run forward to 2100, at the three ceilings on solar and wind.

Builds the walk at 2035, 2050 and 2100 with the forward electricity rule on
(``jobs/electricity_forward.py``), once for each case of the solar-and-wind ceiling (60, 75
and 90%, each with its rate), on the default GDP path. For each region and the world it
prints:

- **Solar and wind's share and the fossil share of generation**, as the rule sets them
  (``rule``) and as the walk's table ends up with them (``walk``). They differ because the
  mix step moves each source from the table's own 2011 amount by its change, and the 2011
  table books part of fossil generation outside its electricity products.
- **Generation**, as the rule estimates it and as the walk produces it, the walk's figure
  brought to the record's scale (its change since 2011 times observed 2011 generation).
- **Power-sector CO2**: the walk's emissions in the power-and-heat group of the sector
  concordance (``hindcast_sectors.model_co2_by_group``). The group includes heat plants
  and combined heat and power (the steam and hot water product), which neither electricity
  step walks: it keeps its 2011 emissions per unit and grows with the economy. Its part is
  printed beside the total (``of_which_heat_gt``).

It also prints, for the central case, **what the need for electricity is made of** and **the
factor on electricity bought** that brings the economy's purchases to that need: how much less
(or more) electricity a unit of output takes than in 2011.

Beside them, as comparison only: the IEA's Current Policies Scenario (WEO 2026) and
CMIP7 Medium's marker run. Nothing here is tuned to them.
Then world CO2 at 2025, 2030, 2050 and 2100 with the forward rule on, central case, and every
other built step on (the crude intensity step among them), as in run ``walk``.

Run with ``just forward-electricity``. Needs the cached baseline. Takes a few minutes: about
a dozen worlds.

References:
  - docs/plans/03-baseline-walk.md — tasks 6 and 10
  - docs/plans/03-research.md — R27, R29
"""

from pathlib import Path

import pandas as pd
import pymrio

from redworlds.config import load_config
from redworlds.engine.electricity import electricity_supply_twh
from redworlds.engine.io_tables import CO2_STRESSOR, GHG_EXTENSION
from redworlds.jobs.build_baseline import WALK_BASE_NAME
from redworlds.jobs.electricity_forward import (
    CASES,
    CENTRAL,
    FOSSIL_CLASS,
    SOLAR_WIND,
    ForwardRule,
    forward_rule,
    load_forward_ledger,
)
from redworlds.jobs.electricity_use import electricity_use_factors, region_generation_twh
from redworlds.jobs.hindcast_electricity import generation_twh
from redworlds.jobs.hindcast_sectors import POWER, load_sector_concordance, model_co2_by_group
from redworlds.jobs.walk_baseline import (
    BASE_YEAR,
    CRUDE_INTENSITY,
    ELECTRICITY_USE,
    STEPS,
    WORLD,
    WalkInputs,
    electricity_need,
    load_walk_inputs,
    production_co2_gt,
    walk_to,
    with_forward_electricity,
)

# EXIOBASE-specific: the heat product inside the power-and-heat group, not walked by either step.
STEAM: str = "Steam and hot water supply services"
GT_PER_GG: float = 1e-6
REPORT_YEARS: tuple[int, ...] = (2035, 2050, 2100)
CO2_YEARS: tuple[int, ...] = (2025, 2030, 2050, 2100)

# Comparison only, never inputs. IEA: World Energy Outlook 2026, Current Policies Scenario,
# report body (CC BY 4.0). Medium: data/baseline/comparison.csv (Van Vuuren et al. 2026,
# marker run).
PUBLISHED: tuple[str, ...] = (
    "IEA Current Policies (WEO 2026): electricity demand 28,500 TWh now and 39,000 TWh in 2035 (demand, which is"
    " less than generation by the losses and plants' own use); solar and wind 35% of generation in 2035; renewables"
    " close to 60% in 2050 and nuclear slightly over 10%, which leaves about 30% fossil.",
    "CMIP7 Medium (marker): electricity-supply CO2 11.1 Gt in 2050; fossil share of generation 50% in 2030,"
    " 30% in 2050, 19% in 2100; electricity 25%, 37% and 50% of final energy in 2030, 2050 and 2100.",
)


def generation_shares(rows: dict[str, float], technology_class: dict[str, str]) -> tuple[float, float, float]:
    """Return (total TWh, solar and wind share, fossil share) of {product: TWh}."""
    total = sum(rows.values())
    solar_wind = sum(rows.get(product, 0.0) for product in SOLAR_WIND)
    fossil = sum(twh for product, twh in rows.items() if technology_class.get(product) == FOSSIL_CLASS)
    return total, solar_wind / total, fossil / total


def walk_mix(world: pymrio.IOSystem, products: list[str]) -> dict[str, dict[str, float]]:
    """Return {region: {product: TWh}} that the walk's table generates."""
    return {region: electricity_supply_twh(world, region, products) for region in world.get_regions()}


def heat_co2_gt(world: pymrio.IOSystem) -> dict[str, float]:
    """Return {region: CO2 in Gt from the steam and hot water product}, which the walk leaves at its 2011 rates."""
    co2 = getattr(world, GHG_EXTENSION).F.loc[CO2_STRESSOR]
    return {region: float(co2[(region, STEAM)]) * GT_PER_GG for region in world.get_regions()}


def report_rows(
    base: pymrio.IOSystem,
    inputs: WalkInputs,
    year: int,
    world: pymrio.IOSystem,
    case: str,
    concordance: dict[str, str],
) -> list[dict]:
    """One row per region and the world: shares, generation and power CO2 for one case and year."""
    products = list(inputs.technology_class)
    table_2011 = region_generation_twh(base, products)
    walk_twh = walk_mix(world, products)
    power = model_co2_by_group(world, concordance).xs(POWER, level="sector")
    rows = []
    heat = heat_co2_gt(world)
    sums: dict[str, dict[str, float]] = {"rule": {}, "walk": {}}
    for region in base.get_regions():
        rule_mix = generation_twh(inputs.generation, region, year)
        observed_2011 = sum(generation_twh(inputs.generation, region, BASE_YEAR).values())
        rule_total, rule_sw, rule_fossil = generation_shares(rule_mix, inputs.technology_class)
        walk_total, walk_sw, walk_fossil = generation_shares(walk_twh[region], inputs.technology_class)
        walk_scaled = walk_total / table_2011[region] * observed_2011
        rows.append(
            {
                "case": case,
                "year": year,
                "region": region,
                "sw_rule": rule_sw,
                "sw_walk": walk_sw,
                "fossil_rule": rule_fossil,
                "fossil_walk": walk_fossil,
                "twh_rule": rule_total,
                "twh_walk": walk_scaled,
                "power_co2_gt": float(power.get(region, 0.0)),
                "of_which_heat_gt": heat[region],
            }
        )
        for key, mix in (("rule", rule_mix), ("walk", walk_twh[region])):
            for product, twh in mix.items():
                sums[key][product] = sums[key].get(product, 0.0) + twh
    frame = pd.DataFrame(rows)
    _, world_sw_rule, world_fossil_rule = generation_shares(sums["rule"], inputs.technology_class)
    _, world_sw_walk, world_fossil_walk = generation_shares(sums["walk"], inputs.technology_class)
    world_row = {
        "case": case,
        "year": year,
        "region": WORLD,
        "sw_rule": world_sw_rule,
        "sw_walk": world_sw_walk,
        "fossil_rule": world_fossil_rule,
        "fossil_walk": world_fossil_walk,
        "twh_rule": frame["twh_rule"].sum(),
        "twh_walk": frame["twh_walk"].sum(),
        "power_co2_gt": frame["power_co2_gt"].sum(),
        "of_which_heat_gt": frame["of_which_heat_gt"].sum(),
    }
    return [*rows, world_row]


def run_case(
    base: pymrio.IOSystem,
    inputs: WalkInputs,
    rule: ForwardRule,
    concordance: dict[str, str],
    years: tuple[int, ...],
) -> tuple[list[dict], dict[int, float]]:
    """Walk one case to each year; return the report rows and {year: world CO2 in Gt}."""
    ahead = with_forward_electricity(inputs, rule)
    rows: list[dict] = []
    world_co2: dict[int, float] = {}
    for year in years:
        world = walk_to(base, year, ahead)
        world_co2[year] = sum(production_co2_gt(world).values())
        if year in REPORT_YEARS:
            rows += report_rows(base, ahead, year, world, rule.case, concordance)
        print(f"  {rule.case} {year}: world CO2 {world_co2[year]:.2f} Gt")
    return rows, world_co2


def implied_factors(base: pymrio.IOSystem, inputs: WalkInputs, years: tuple[int, ...]) -> pd.DataFrame:
    """Return the factor on electricity bought by region and year, against the 2011 table.

    One solve a year: the world with every step but the use step (and the crude step, which
    changes no output).
    """
    others = tuple(step for step in STEPS if step not in (ELECTRICITY_USE, CRUDE_INTENSITY))
    products = list(inputs.technology_class)
    return pd.DataFrame(
        {
            year: electricity_use_factors(
                walk_to(base, year, inputs, others), base, inputs.generation, products, year, BASE_YEAR
            )
            for year in years
        }
    )


def print_need(parts: dict[str, pd.DataFrame], factors: pd.DataFrame) -> None:
    """Print each part of the need for electricity, and the factors it implies."""
    print("\nThe need for electricity, central case, TWh:")
    for name, part in parts.items():
        print(f"\n  {name}")
        table = part.loc[list(CO2_YEARS)].T
        table.loc[WORLD] = table.sum()
        print(table.round(0).to_string())
    print("\nThe factor on electricity bought per unit of output, against 2011:")
    print(factors.round(3).to_string())


def print_report(results: pd.DataFrame, world_co2: dict[int, float]) -> None:
    """Print the world table, the regional tables and the comparison lines."""
    pd.set_option("display.width", 200)
    percent = ["sw_rule", "sw_walk", "fossil_rule", "fossil_walk"]
    shown = results.copy()
    shown[percent] = (shown[percent] * 100).round(1)
    shown[["twh_rule", "twh_walk"]] = shown[["twh_rule", "twh_walk"]].round(0)
    shown[["power_co2_gt", "of_which_heat_gt"]] = shown[["power_co2_gt", "of_which_heat_gt"]].round(2)
    shown["walk_over_rule_twh"] = (results["twh_walk"] / results["twh_rule"]).round(3)

    print("\nWorld (shares in %, generation in TWh at the record's scale, power-and-heat CO2 in Gt):")
    print(shown[shown["region"] == WORLD].drop(columns="region").to_string(index=False))
    for case in CASES:
        print(f"\nBy region, case {case}:")
        print(shown[(shown["case"] == case) & (shown["region"] != WORLD)].drop(columns="case").to_string(index=False))

    print("\nPublished figures, for comparison only:")
    for line in PUBLISHED:
        print(f"  - {line}")

    print("\nWorld CO2 with the forward rule on and every other built step (default GDP path, central case), Gt:")
    print("  " + ", ".join(f"{year}: {value:.2f}" for year, value in sorted(world_co2.items())))


def main() -> None:
    """Run the three cases and print the report."""
    worlds_path = Path(load_config()["data"]["worlds_path"])
    base = pymrio.load_all(worlds_path / WALK_BASE_NAME)
    inputs = load_walk_inputs()
    ledger = load_forward_ledger()
    concordance = load_sector_concordance()

    rows: list[dict] = []
    central_co2: dict[int, float] = {}
    for case in CASES:
        rule = forward_rule(ledger, case)
        years = tuple(sorted({*REPORT_YEARS, *CO2_YEARS})) if case == CENTRAL else REPORT_YEARS
        case_rows, world_co2 = run_case(base, inputs, rule, concordance, years)
        rows += case_rows
        if case == CENTRAL:
            central_co2 = world_co2
    print_report(pd.DataFrame(rows), central_co2)
    central = forward_rule(ledger, CENTRAL)
    ahead = with_forward_electricity(inputs, central)
    print_need(electricity_need(inputs, central), implied_factors(base, ahead, CO2_YEARS))


if __name__ == "__main__":
    main()
