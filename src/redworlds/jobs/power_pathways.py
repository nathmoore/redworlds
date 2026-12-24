"""Report: the electricity rule's mix by region, for each named pathway, in seconds and with no walk.

``just forward-electricity`` walks the whole table to read power's CO2. This reads the rule alone: what
generates each region's electricity in 2035, 2050 and 2100, the hours of battery and the ceiling behind it, how fast
each region builds, and how many fossil plants are kept beside how many run. It
is where a change to the rule is looked at first.

A **pathway** is one setting of the rule's dials, named in ``data/baseline/power_pathways.csv``. The first is the walk's
own. Each stands beside a published path, as a comparison and not a target.

Run with ``just power-pathways``.

References:
  - docs/plans/04-power-pathways.md — tasks 1 to 5
"""

from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd

from redworlds.jobs.electricity_demand import total_demand
from redworlds.jobs.electricity_forward import (
    FOSSIL,
    HYDRO,
    NUCLEAR,
    RECORD_LAST_YEAR,
    SOLAR_WIND,
    ForwardRule,
    forward_rule,
    load_forward_ledger,
    solar_wind_rate,
    usable_share,
)
from redworlds.jobs.firm_power import firm_table, load_clean_firm_capacity
from redworlds.jobs.prepare_electricity import BASELINE_DATA
from redworlds.jobs.prepare_usable_solar_wind import UsableShares, usable_source
from redworlds.jobs.technology_recipes import WORLD
from redworlds.jobs.walk_baseline import (
    WalkInputs,
    electricity_need,
    grid_inputs,
    load_walk_inputs,
    with_forward_electricity,
)

PATHWAYS_FILE = BASELINE_DATA / "power_pathways.csv"
REPORT_YEARS: tuple[int, ...] = (2035, 2050, 2100)
OTHER_CLEAN: str = "Other clean"
GROUPS: dict[str, tuple[str, ...]] = {
    "Solar and wind": SOLAR_WIND,
    "Hydro": (HYDRO,),
    "Nuclear": (NUCLEAR,),
    "Fossil": FOSSIL,
}
TOTAL: str = "TWh"


def mix_table(generation: pd.DataFrame, years: tuple[int, ...] = (RECORD_LAST_YEAR, *REPORT_YEARS)) -> pd.DataFrame:
    """Return each group's share of generation, and total TWh, by year and region with the world last.

    Args:
        generation: ``region, year, variable, value`` in TWh, the record with the forward years after it.
        years: The years to give.
    """
    group_of = {product: name for name, products in GROUPS.items() for product in products}
    kept = generation[generation["year"].isin(years)]
    kept = kept.assign(group=kept["variable"].map(group_of).fillna(OTHER_CLEAN))
    twh = kept.pivot_table(index=["year", "region"], columns="group", values="value", aggfunc="sum", fill_value=0.0)
    world = twh.groupby(level="year").sum()
    world.index = pd.MultiIndex.from_product([world.index, [WORLD]], names=twh.index.names)
    twh = pd.concat([twh, world]).reindex(columns=[*GROUPS, OTHER_CLEAN], fill_value=0.0)
    order = [*sorted(set(kept["region"])), WORLD]
    twh = twh.reindex(pd.MultiIndex.from_product([sorted(set(kept["year"])), order], names=twh.index.names))
    total = twh.sum(axis="columns")
    return twh.div(total, axis="index").assign(**{TOTAL: total})


def ceiling_table(rule: ForwardRule, regions: list[str], years: tuple[int, ...] = REPORT_YEARS) -> pd.DataFrame:
    """Return the share solar and wind may reach by region and year, under the year's hours of battery."""
    known = sorted(rule.battery_hours)
    hours = [float(np.interp(year, known, [rule.battery_hours[y] for y in known])) for year in years]
    table = pd.DataFrame({year: [usable_share(rule, region, year) for region in regions] for year in years}, regions)
    table.loc["Battery hours"] = hours
    return table


def pace_table(inputs: WalkInputs, rule: ForwardRule, year: int = 2050) -> pd.DataFrame:
    """Return each region's speed for solar and wind, and the fossil share each choice of speed gives in ``year``.

    The columns are the shared speed, the region's own, and the rule's mix of the two.
    """
    choices = {"shared": 0.0, "own": 1.0, "used": rule.own_pace}
    regions = sorted(set(inputs.generation["region"]))
    columns = {}
    for name, weight in choices.items():
        chosen = replace(rule, own_pace=weight)
        speeds = {region: solar_wind_rate(chosen, inputs.generation, region) for region in regions}
        columns["speed", name] = pd.Series(speeds)
        columns[f"fossil {year}", name] = mix_table(case_generation(inputs, chosen), (year,)).loc[year, "Fossil"]
    return pd.DataFrame(columns).reindex([*regions, WORLD])


def kept_table(inputs: WalkInputs, rule: ForwardRule) -> pd.DataFrame:
    """Return firm plant in GW, and how much of the year fossil plants run in %, by year and region."""
    firm = firm_table(
        case_generation(inputs, rule),
        rule,
        grid_inputs(inputs).fossil_capacity,
        load_clean_firm_capacity(),
        REPORT_YEARS,
    )
    runs = [column for column in firm.columns if column.startswith("runs_")]
    firm[runs] *= 100
    by_year = firm.drop(columns="fossil_twh").swaplevel().sort_index(level="year", sort_remaining=False)
    return by_year.round(0).astype(int)


def case_generation(inputs: WalkInputs, rule: ForwardRule) -> pd.DataFrame:
    """Return the record's generation with one rule's forward years after it."""
    return with_forward_electricity(inputs, rule).generation


def load_pathways(path: Path = PATHWAYS_FILE) -> pd.DataFrame:
    """Load the named pathways, one row each by name; the first is the one the walk uses."""
    return pd.read_csv(path, comment="#").set_index("pathway")


def pathway_rule(ledger: pd.DataFrame, settings: pd.Series, usable: UsableShares | None = None) -> ForwardRule:
    """Return the forward rule for one pathway: a case for each dial, and nuclear's own path where it gives one."""
    speed, storage, ceiling = (
        forward_rule(ledger, str(settings[dial]), usable=usable) for dial in ("speed", "storage", "ceiling")
    )
    nuclear = {
        year: float(settings[f"nuclear_{year}"]) for year in (2035, 2050) if pd.notna(settings[f"nuclear_{year}"])
    }
    central = forward_rule(ledger, usable=usable)
    return replace(
        central,
        rate=speed.rate,
        own_pace=speed.own_pace,
        battery_hours=storage.battery_hours,
        ceiling=ceiling.ceiling,
        nuclear_multipliers=central.nuclear_multipliers | nuclear,
    )


def main() -> None:
    """Print the pathways side by side, then the one in use in full."""
    inputs = load_walk_inputs()
    ledger = load_forward_ledger()
    pathways = load_pathways()
    rules = {str(name): pathway_rule(ledger, settings) for name, settings in pathways.iterrows()}
    mixes = {name: mix_table(case_generation(inputs, rule)) for name, rule in rules.items()}
    in_use = next(iter(rules))
    print(f"What solar and wind can supply is read from {usable_source()}.")

    world = pd.concat({name: mix.xs(WORLD, level="region").loc[list(REPORT_YEARS)] for name, mix in mixes.items()})
    print(f"\n=== The pathways side by side ('{in_use}' is the walk's) ===\nWorld, share of generation, %:")
    print(_percent(world.drop(columns=TOTAL)).to_string())
    print("\nBeside a published path, 2050, %:")
    ours = world.xs(2050, level=1)[["Solar and wind", "Fossil"]]
    theirs = pathways[["relative_solar_wind_2050", "relative_fossil_2050"]]
    print((100 * ours.join(theirs)).round(0).join(pathways["relative"]).to_string(na_rep="-"))
    print("\nFossil share by region, %:")
    fossil = pd.DataFrame({name: mix["Fossil"] for name, mix in mixes.items()})
    print(_percent(fossil.loc[list(REPORT_YEARS)]).to_string())

    rule, mix = rules[in_use], mixes[in_use]
    print(f"\n=== {in_use} ===\nThe most of what other clean supply leaves that solar and wind can reach:")
    print(ceiling_table(rule, [*sorted(set(inputs.generation["region"])), WORLD]).round(2).to_string())
    print("\nShare of generation, %, and TWh:")
    print(_percent(mix.drop(columns=TOTAL)).assign(**{TOTAL: mix[TOTAL].round(0).astype(int)}).to_string())
    print("\nHow fast each region builds solar and wind (a year), and its fossil share for each choice:")
    print(pace_table(inputs, rule).round(2).to_string())
    print("\nPlants kept and plants run, GW and % of the year (jobs/firm_power.py):")
    print(kept_table(inputs, rule).to_string())
    need = total_demand(electricity_need(inputs, rule))
    print(f"\nNeed, world, TWh: {need.sum(axis='columns').loc[[RECORD_LAST_YEAR, *REPORT_YEARS]].round(0).to_dict()}")


def _percent(shares: pd.DataFrame) -> pd.DataFrame:
    """Return shares as whole per cent."""
    return (100 * shares).round(0).astype(int)


if __name__ == "__main__":
    main()
