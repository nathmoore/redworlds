"""The sensitivity report: what each named assumption is worth in CO2, one at a time.

The walk rests on a short list of assumptions about technology that nobody can be sure of
(``docs/design/technology_change.md``). Each has a low, a central and a high case. This job
moves one to its low or its high case, leaves every other at its central one, walks again to
2040, 2050 and 2100, and gives the difference in CO2 from the central walk, for the world and
for each region.

**Solar and wind** are also moved one dial at a time (storage and the ceiling, the speed), since they weigh the most.

**More electricity can be met in two ways.** Data centres, electric cars and electric heating
change how much electricity is needed. If nobody saw it coming, clean supply stays as it was
planned and fossil plants take the difference. If the grid was planned for it, clean supply
grows with the need. The two are run side by side, and the truth sits between them.

**Capture and removal** are outside the table, so they need no walk (``jobs/capture_removal.py``).

It also prints **the outside view**: how much each kind of clean supply has to add in a year
on the central path and its two cases, beside the most the world has ever added in a year. It
informs and caps nothing.

Writes ``<worlds_path>/sensitivity.csv``: ``assumption, case, met_by, year, region, co2_gt,
change_gt``. Run with ``just sensitivity``. Needs the cached base table; a few minutes.

References:
  - docs/plans/03-baseline-walk.md — task 15
  - docs/design/technology_change.md — the assumptions and the outside view
"""

from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace
from functools import partial
from pathlib import Path

import pandas as pd

from redworlds.config import load_config
from redworlds.jobs.buildings import load_buildings_path
from redworlds.jobs.capture_removal import CAPTURE, REMOVAL, taken_out
from redworlds.jobs.electricity_demand import total_demand
from redworlds.jobs.electricity_forward import (
    CENTRAL,
    NUCLEAR,
    SOLAR,
    SOLAR_WIND,
    WIND,
    ForwardRule,
    forward_rule,
    load_forward_ledger,
)
from redworlds.jobs.road_transport import load_road_path
from redworlds.jobs.walk_baseline import (
    WORLD,
    WalkInputs,
    electricity_need,
    load_walk_base,
    load_walk_inputs,
    materials_inputs,
    production_co2_gt,
    walk_to,
    with_forward_electricity,
)

SENSITIVITY_FILE: str = "sensitivity.csv"
YEARS: tuple[int, ...] = (2040, 2050, 2100)
# As in jobs/walk_baseline.py: each worker holds a few worlds of about 120 MB.
PARALLEL_RUNS: int = 3

# Who meets a change in the need for electricity.
FOSSIL_MEETS_IT: str = "fossil plants"
PLANNED: str = "a grid planned for it"
NOT_A_NEED: str = "-"

EXPERIENCE_EXPONENT: str = "experience_exponent"
# The error band Way et al. 2022 give on each learning rate (Document S1): exponent, plus or minus.
EXPERIENCE_BAND: dict[str, float] = {SOLAR: 0.043, WIND: 0.041}

Settings = tuple[WalkInputs, ForwardRule]


@dataclass(frozen=True)
class Variant:
    """One assumption moved to one case.

    Attributes:
        assumption: What is moved, as the report names it.
        case: ``low`` or ``high``: the assumption's own low or high, not CO2's.
        move: Takes the central inputs and rule and returns them with the assumption moved.
        met_by: Who meets the change in the need for electricity, where there is one.
    """

    assumption: str
    case: str
    move: Callable[[WalkInputs, ForwardRule], Settings]
    met_by: str = NOT_A_NEED


def solar_wind_moved(inputs: WalkInputs, rule: ForwardRule, case: str, dials: tuple[str, ...]) -> Settings:
    """Move solar and wind's named dials, such as ``ceiling`` or ``rate``, to a case and leave the others."""
    moved = forward_rule(load_forward_ledger(), case)
    return inputs, replace(rule, **{dial: getattr(moved, dial) for dial in dials})


def fusion_moved(inputs: WalkInputs, rule: ForwardRule, case: str) -> Settings:
    """Move fusion to a case."""
    return inputs, forward_rule(load_forward_ledger(), rule.case, fusion=case)


def data_centres_moved(inputs: WalkInputs, rule: ForwardRule, case: str) -> Settings:
    """Move data centres to a case."""
    return inputs, forward_rule(load_forward_ledger(), rule.case, data_centres=case)


def cars_moved(inputs: WalkInputs, rule: ForwardRule, case: str) -> Settings:
    """Move electric vehicles' share of sales to a case."""
    return replace(inputs, road=load_road_path(materials_inputs(inputs).history, inputs.economy, case)), rule


def heating_moved(inputs: WalkInputs, rule: ForwardRule, case: str) -> Settings:
    """Move the pace at which heating leaves fuel to a case."""
    history = materials_inputs(inputs).history
    return replace(inputs, buildings=load_buildings_path(history, inputs.economy, case)), rule


def learning_moved(inputs: WalkInputs, rule: ForwardRule, case: str) -> Settings:
    """Move how fast solar and wind get cheaper to an end of the published error band."""
    return replace(inputs, technology_costs=shifted_learning(inputs.technology_costs, case)), rule


def shifted_learning(costs: pd.DataFrame, case: str) -> pd.DataFrame:
    """Return the cost table with each learning exponent at the low or high end of its band."""
    if case not in ("low", "high"):
        raise ValueError(f"learning moves to 'low' or 'high'; got {case!r}")
    sign = 1.0 if case == "high" else -1.0
    shifted = costs.copy()
    for product, band in EXPERIENCE_BAND.items():
        row = (shifted["technology"] == product) & (shifted["variable"] == EXPERIENCE_EXPONENT)
        if row.sum() != 1:
            raise ValueError(f"expected one {EXPERIENCE_EXPONENT!r} row for {product!r}, found {row.sum()}")
        shifted.loc[row, "value"] += sign * band
    return shifted


NEED_MOVERS: dict[str, Callable[..., Settings]] = {
    "Data centres": data_centres_moved,
    "Electric cars and trucks": cars_moved,
    "Heating off fuel": heating_moved,
}


def variants() -> tuple[Variant, ...]:
    """Return every assumption at its low and high case."""
    supply: dict[str, Callable[..., Settings]] = {
        "Solar and wind": partial(solar_wind_moved, dials=("ceiling", "battery_hours", "rate", "own_pace")),
        "Solar and wind: how far storage lets them go": partial(solar_wind_moved, dials=("ceiling", "battery_hours")),
        "Solar and wind: the speed alone": partial(solar_wind_moved, dials=("rate", "own_pace")),
        "Solar and wind: how fast they get cheaper": learning_moved,
        "Fusion": fusion_moved,
    }
    rows = [Variant(name, case, partial(move, case=case)) for name, move in supply.items() for case in ("low", "high")]
    rows += [
        Variant(name, case, partial(move, case=case), met_by)
        for name, move in NEED_MOVERS.items()
        for case in ("low", "high")
        for met_by in (FOSSIL_MEETS_IT, PLANNED)
    ]
    return tuple(rows)


def settings(variant: Variant | None, inputs: WalkInputs) -> tuple[WalkInputs, ForwardRule]:
    """Return the walk's inputs extended past the record, with one assumption moved (or none)."""
    rule = forward_rule(load_forward_ledger())
    if variant is None:
        return with_forward_electricity(inputs, rule), rule
    planned = total_demand(electricity_need(inputs, rule)) if variant.met_by == FOSSIL_MEETS_IT else None
    moved, moved_rule = variant.move(inputs, rule)
    return with_forward_electricity(moved, moved_rule, clean_planned_for=planned), moved_rule


def walk_variant(variant: Variant | None) -> pd.DataFrame:
    """Walk to each of ``YEARS`` with one assumption moved; return CO2 by year and region, and the world."""
    base = load_walk_base()
    ahead, _ = settings(variant, load_walk_inputs())
    rows = []
    for year in YEARS:
        co2 = production_co2_gt(walk_to(base, year, ahead))
        rows += [
            {"year": year, "region": region, "co2_gt": value}
            for region, value in (co2 | {WORLD: sum(co2.values())}).items()
        ]
    frame = pd.DataFrame(rows)
    frame.insert(0, "met_by", NOT_A_NEED if variant is None else variant.met_by)
    frame.insert(0, "case", CENTRAL if variant is None else variant.case)
    frame.insert(0, "assumption", CENTRAL if variant is None else variant.assumption)
    return frame


def with_change(walked: pd.DataFrame) -> pd.DataFrame:
    """Add ``change_gt``: each row's CO2 less the central walk's in the same year and region."""
    central = walked[walked["assumption"] == CENTRAL].set_index(["year", "region"])["co2_gt"]
    index = pd.MultiIndex.from_frame(walked[["year", "region"]])
    return walked.assign(change_gt=walked["co2_gt"].to_numpy() - central.reindex(index).to_numpy())


def capture_removal_rows(central_world: pd.Series) -> pd.DataFrame:
    """Return rows for capture and removal: the walk's world CO2 less each case, against the central amounts.

    The walk's own figure is before either is taken off, so the change is measured from the walk less
    the central amounts, and a high case lowers CO2.

    Args:
        central_world: {year: world CO2 in Gt} of the central walk.
    """
    central = taken_out(central_world.index)
    rows = []
    for kind, name in ((CAPTURE, "Capture at plants"), (REMOVAL, "Removal from the air")):
        for case in ("low", "high"):
            change = central[kind] - taken_out(central_world.index, case)[kind]
            rows += [
                {
                    "assumption": name,
                    "case": case,
                    "met_by": NOT_A_NEED,
                    "year": year,
                    "region": WORLD,
                    "co2_gt": central_world[year] + change[year],
                    "change_gt": change[year],
                }
                for year in central_world.index
            ]
    return pd.DataFrame(rows)


def most_added_in_a_year(twh: pd.Series, first_year: int, last_year: int) -> float:
    """Return the largest rise from one year to the next within a span, in TWh."""
    return float(twh.sort_index().diff().loc[first_year:last_year].max())


def outside_view(record_to: int = 2025) -> pd.DataFrame:
    """Return the most TWh added in a year: on record, and on each case's path, for clean supply."""
    inputs = load_walk_inputs()
    ledger = load_forward_ledger()
    groups = {"Solar and wind": list(SOLAR_WIND), "Nuclear (with fusion)": [NUCLEAR]}
    rows: dict[str, dict[str, float]] = {name: {} for name in groups}
    for case in ("low", CENTRAL, "high"):
        ahead = with_forward_electricity(inputs, forward_rule(ledger, case, fusion=case))
        for name, products in groups.items():
            made = ahead.generation[ahead.generation["variable"].isin(products)].groupby("year")["value"].sum()
            rows[name]["most in a year on record"] = most_added_in_a_year(made, int(made.index.min()), record_to)
            rows[name][f"{case} path, to 2050"] = most_added_in_a_year(made, record_to + 1, 2050)
            rows[name][f"{case} path, 2051-2100"] = most_added_in_a_year(made, 2051, 2100)
    return pd.DataFrame(rows).T


def world_table(results: pd.DataFrame) -> pd.DataFrame:
    """Return the change in world CO2: a row per assumption and way of meeting it, low and high by year."""
    world = results[(results["region"] == WORLD) & (results["assumption"] != CENTRAL)]
    table = world.pivot_table(
        index=["assumption", "met_by"], columns=["year", "case"], values="change_gt", aggfunc="sum"
    )
    table = table.reindex(columns=pd.MultiIndex.from_product([YEARS, ("low", "high")], names=["year", "case"]))
    return table.loc[table[2050].abs().max(axis="columns").sort_values(ascending=False).index]


def region_table(results: pd.DataFrame, year: int) -> pd.DataFrame:
    """Return the change in each region's CO2 in one year: a row per assumption, case and way of meeting it."""
    rows = results[(results["region"] != WORLD) & (results["assumption"] != CENTRAL) & (results["year"] == year)]
    return rows.pivot_table(index=["assumption", "met_by", "case"], columns="region", values="change_gt")


def main() -> None:
    """Walk every variant, write the table and print the report."""
    runs: list[Variant | None] = [None, *variants()]
    with ProcessPoolExecutor(max_workers=PARALLEL_RUNS) as pool:
        results = with_change(pd.concat(pool.map(walk_variant, runs), ignore_index=True))
    is_central = (results["assumption"] == CENTRAL) & (results["region"] == WORLD)
    central_world = results[is_central].set_index("year")["co2_gt"]
    results = pd.concat([results, capture_removal_rows(central_world)], ignore_index=True)
    destination = Path(load_config()["data"]["worlds_path"]) / SENSITIVITY_FILE
    results.to_csv(destination, index=False)

    with pd.option_context("display.width", 220, "display.max_columns", None, "display.max_rows", None):
        print("World CO2, central walk, Gt:", central_world.round(1).to_dict())
        print("\nChange in world CO2 when one assumption moves to its low or high case, Gt a year:")
        print(world_table(results).round(2).to_string())
        for year in (2050, 2100):
            print(f"\nBy region, {year}, Gt a year:")
            print(region_table(results, year).round(2).to_string())
        print("\nThe outside view: the most added in one year, TWh (it informs and caps nothing):")
        print(outside_view().round(0).to_string())
    print(f"\nWrote {destination}")


if __name__ == "__main__":
    main()
