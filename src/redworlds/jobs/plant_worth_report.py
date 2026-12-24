"""Report: what the power-station tapes are worth when a TWh does not always replace a TWh.

The tape table counts one TWh of fossil power replaced for each TWh a new plant makes. This solves the
power-station tapes on the same walked worlds a second time, with what the hourly model says a steady plant
replaces (``jobs/prepare_plant_worth.py``), and prints both. It writes nothing.

Run with ``just plant-worth`` (a 2040 opening) or ``just plant-worth 2050``.

References:
  - docs/plans/04-power-pathways.md — task 14
"""

import argparse
from pathlib import Path

import pandas as pd

from redworlds.config import load_config
from redworlds.engine.io_tables import emissions_to_tonnes
from redworlds.engine.scoring import WINDOW_START
from redworlds.jobs.electricity_forward import forward_rule, load_forward_ledger
from redworlds.jobs.export_tape_table import BRICK_TONNES, load_table_inputs, solve_over_window
from redworlds.jobs.prepare_plant_worth import load_plant_worth, worth_in_walk
from redworlds.jobs.walk_baseline import load_walk_inputs, with_forward_electricity


def worth_by_year(region: str, years: list[int]) -> dict[int, float]:
    """Return {year: TWh of fossil power a steady plant's TWh replaces} in one region of the central walk."""
    rule = forward_rule(load_forward_ledger())
    generation = with_forward_electricity(load_walk_inputs(), rule).generation
    table = load_plant_worth()
    return {year: worth_in_walk(table, generation, rule, region, year) for year in years}


def main(arguments: list[str] | None = None) -> None:
    """Print each power-station tape's cover, in Gt CO2e over the window, both ways."""
    parser = argparse.ArgumentParser(description="Solve the power-station tapes one for one and by the hourly model.")
    parser.add_argument("opening_year", nargs="?", type=int, choices=sorted(BRICK_TONNES), default=WINDOW_START)
    opening_year = parser.parse_args(arguments).opening_year
    loaded = load_table_inputs(opening_year, Path(load_config()["data"]["worlds_path"]))
    worlds, inputs = loaded["worlds"], loaded["inputs"]
    to_gt = emissions_to_tonnes(worlds[opening_year], 1.0, inputs.extension, inputs.stressor) / 1e9
    rows = {}
    for key, record in loaded["records"].items():
        if record["wing"] != "build":
            continue
        worth = worth_by_year(inputs.region_names[record["region_id"]], sorted(worlds))
        scored = [
            solve_over_window(worlds, record, inputs, loaded["base"], replaced_per_twh=replaced)[0].cumulative_curve
            for replaced in (None, worth)
        ]
        rows[key] = {f"TWh replaced {year}": value for year, value in worth.items()} | {
            "Gt, one for one": scored[0] * to_gt,
            "Gt, hourly model": scored[1] * to_gt,
            "ratio": scored[1] / scored[0],
        }
    print(f"Power-station tapes, one cover each, {opening_year} to 2100 (walk {loaded['stamp']}):")
    print(pd.DataFrame(rows).T.round(3).to_string())


if __name__ == "__main__":
    main()
