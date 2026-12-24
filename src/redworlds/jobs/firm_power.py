"""Report: how many plants are kept for when the sun and wind stop, and how much they run.

A plant that is kept is not a plant that runs. Only running makes much CO2, so the walk counts what fossil
plants *make* (``jobs/electricity_forward.py``) and never asks how many must *stand ready*. This asks, for each
region and year, and changes nothing in the walk.

**The rule.** A region keeps as much firm plant for each unit of its average use as it had in 2025. Firm plant is
what can be called on: hydro, nuclear, bioenergy, geothermal, coal, gas and oil. Clean firm plants grow with
what they make. Fossil plants are the walk's own fleet, those of today still standing and the new ones it
builds, and any more that the region needs to stay as well covered as in 2025: *extra backup*.

**Batteries** are counted both ways, in full and not at all, because the answer turns on it. A three-hour
battery covers an evening and not a still week in winter. The truth lies between. Only batteries beyond 2025's, for
each unit of use, are counted, because the 2025 ratio was reached with those already there.

Printed by ``just power-pathways``.

References:
  - docs/plans/04-power-pathways.md — task 4; task 10 replaces the ratio with the hardest hours
"""

from pathlib import Path

import numpy as np
import pandas as pd

from redworlds.engine.plant_stock import plants_kept, standing_capacity
from redworlds.jobs.electricity_forward import (
    FOSSIL,
    HOURS_PER_YEAR_THOUSANDS,
    RECORD_LAST_YEAR,
    ForwardRule,
    fossil_fleet,
)
from redworlds.jobs.prepare_electricity import BASELINE_DATA

CLEAN_FIRM_CAPACITY = BASELINE_DATA / "clean_firm_capacity.csv"


def load_clean_firm_capacity(path: Path = CLEAN_FIRM_CAPACITY) -> pd.DataFrame:
    """Load installed hydro, nuclear, bioenergy and geothermal plant: ``region, year, variable, value`` in GW."""
    return pd.read_csv(path, comment="#")[["region", "year", "variable", "value"]]


def battery_gw(rule: ForwardRule, average_use_gw: float, year: int) -> float:
    """Return the GW of the batteries that hold the year's hours of average use, at the rule's hours for each GW."""
    years = sorted(rule.battery_hours)
    hours = float(np.interp(year, years, [rule.battery_hours[y] for y in years]))
    return average_use_gw * hours / rule.battery_hours_per_gw


def fossil_fleet_gw(rule: ForwardRule, capacity: pd.DataFrame, start_twh: dict[str, float], made: pd.Series) -> float:
    """Return the GW of fossil plant one region has in a year of the walk: today's still standing, and new.

    Args:
        rule: The forward rule.
        capacity: The region's installed fossil capacity rows.
        start_twh: {product: TWh in 2025}.
        made: {product: TWh in the year}, whose name is the year.
    """
    year = int(str(made.name))
    wide = capacity.pivot(index="year", columns="variable", values="value").loc[:RECORD_LAST_YEAR]
    could_make, new_shares = fossil_fleet(rule, capacity, start_twh, year)
    standing = sum(
        float(standing_capacity(wide[product], rule.plant_life[product], year).loc[year]) for product in FOSSIL
    )
    new_twh = max(sum(float(made.get(p, 0.0)) for p in FOSSIL) - float(could_make.loc[year].sum()), 0.0)
    per_gw = {p: start_twh.get(p, 0.0) / float(wide[p].iloc[-1]) for p in FOSSIL if wide[p].iloc[-1] > 0.0}
    return standing + sum(new_twh * share / per_gw[p] for p, share in new_shares.items() if share > 0.0)


def firm_table(
    generation: pd.DataFrame,
    rule: ForwardRule,
    fossil_capacity: pd.DataFrame,
    clean_capacity: pd.DataFrame,
    years: tuple[int, ...],
) -> pd.DataFrame:
    """Return firm plant by region and year, in GW, and the share of the year fossil plants run.

    Args:
        generation: TWh by region, year and source, the record with the forward years after it.
        rule: The forward rule that made them.
        fossil_capacity: Installed coal, gas and oil plant.
        clean_capacity: Installed hydro, nuclear, bioenergy and geothermal plant (:func:`load_clean_firm_capacity`).
        years: The years to give; 2025 is given as well, for comparison.

    Returns:
        By region and year: the firm plant needed, clean firm plant, batteries added, the walk's own fossil fleet,
        and the fossil plant kept and the share of the year it runs, with batteries counted in full and not at all.
    """
    rows = []
    for region, made in generation.groupby("region"):
        twh = made.pivot_table(index="year", columns="variable", values="value", aggfunc="sum", fill_value=0.0)
        start = twh.loc[RECORD_LAST_YEAR]
        fossil = fossil_capacity[fossil_capacity["region"] == region]
        clean = clean_capacity[(clean_capacity["region"] == region) & (clean_capacity["year"] == RECORD_LAST_YEAR)]
        clean_gw = clean.set_index("variable")["value"]
        clean_gw = clean_gw[[product for product in clean_gw.index if start.get(product, 0.0) > 0.0]]
        fossil_now = float(fossil.loc[fossil["year"] == RECORD_LAST_YEAR, "value"].sum())
        firm_per_gw = (float(clean_gw.sum()) + fossil_now) / (float(start.sum()) / HOURS_PER_YEAR_THOUSANDS)
        for year in (RECORD_LAST_YEAR, *years):
            average_use = float(twh.loc[year].sum()) / HOURS_PER_YEAR_THOUSANDS
            row = {
                "region": region,
                "year": year,
                "needed": firm_per_gw * average_use,
                "clean": float((clean_gw * twh.loc[year, clean_gw.index] / start[clean_gw.index]).sum()),
                "batteries": battery_gw(rule, average_use, year) - battery_gw(rule, average_use, RECORD_LAST_YEAR),
                "fleet": fossil_fleet_gw(rule, fossil, start.to_dict(), twh.loc[year]),
                "fossil_twh": float(twh.loc[year].reindex(list(FOSSIL), fill_value=0.0).sum()),
            }
            for name, counted in (("with_batteries", row["batteries"]), ("without", 0.0)):
                row[f"kept_{name}"] = plants_kept(row["needed"], row["clean"] + counted, row["fleet"])
            rows.append(row)
    table = pd.DataFrame(rows).set_index(["region", "year"])
    world = table.groupby(level="year").sum()
    world.index = pd.MultiIndex.from_product([["World"], world.index], names=table.index.names)
    table = pd.concat([table, world])
    for name in ("with_batteries", "without"):
        table[f"runs_{name}"] = table["fossil_twh"] / (table[f"kept_{name}"] * HOURS_PER_YEAR_THOUSANDS)
    return table
