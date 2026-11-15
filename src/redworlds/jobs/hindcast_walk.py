"""The walk so far, run as a hindcast against observed CO2.

Builds each checkpoint year from the 2011 table once per built step, adding one step each
time, and compares world and regional CO2 with what was observed:

- **Economy size only.** Each region's final demand scaled by its real GDP growth; every
  recipe and emission rate as in 2011. This is "the 2011 world, bigger".
- **With spending mix.** The same, with each region's household basket moved by the growth
  in its income per head (real GDP per person) and published income elasticities.
- **With electricity mix.** The same again, with each source of each region's generation
  moved by its observed change, and wind and solar described by recipes.
- **With electricity use.** The same again, with electricity bought per unit of output set
  so that each region's generation has changed as observed.

The gap that remains between the last run and the observed figure is what the steps not
yet built have to explain. ``jobs/hindcast_sectors.py`` shows which sectors it sits in.

Observed CO2 is the Global Carbon Budget's fossil and industrial series as distributed in
Our World in Data's CO2 dataset, read from a local download and not committed. Regional
figures are territorial and leave out international aviation and shipping, which the table
books to the regions that operate them; the world figure includes them.

Run with ``just hindcast-walk``. Needs the cached baseline, the prepared tables in
``data/baseline/`` and the CO2 download described in data/README.md.

References:
  - docs/design/baseline_walk.md — the design
  - docs/design/how_we_predict_the_future.md — what goes in, and what is assumed
  - docs/plans/03-baseline-walk.md — the scoreboard; earlier results in 03-history.md
"""

from pathlib import Path

import pandas as pd
import pymrio

from redworlds.config import load_config
from redworlds.engine.io_tables import CO2_STRESSOR, GHG_EXTENSION
from redworlds.jobs.build_baseline import BASELINE_NAME
from redworlds.jobs.prepare_electricity import REPO_ROOT, load_country_regions
from redworlds.jobs.walk_baseline import (
    BASE_YEAR,
    CHECKPOINT_YEARS,
    STEPS,
    WalkInputs,
    income_changes,
    load_walk_inputs,
    shift_all_spending,
    walk_to,
)

__all__ = ["hindcast", "income_changes", "observed_co2_gt", "production_co2_gt", "shift_all_spending"]

OBSERVED_CO2_RAW = REPO_ROOT / "data" / "owid" / "owid-co2-data.csv"
GT_PER_GG: float = 1e-6
GT_PER_MT: float = 1e-3
WORLD: str = "World"


def production_co2_gt(mrio: pymrio.IOSystem) -> dict[str, float]:
    """Return {region: CO2 emitted in the region, in Gt}: its industries plus its households."""
    account = getattr(mrio, GHG_EXTENSION)
    industry = account.F.loc[CO2_STRESSOR].groupby(level=0).sum()
    households = account.F_Y.loc[CO2_STRESSOR].groupby(level=0).sum()
    return ((industry + households) * GT_PER_GG).to_dict()


def observed_co2_gt(raw: pd.DataFrame, country_regions: dict[str, str]) -> pd.DataFrame:
    """Sum observed country CO2 into game regions, with the world total beside them.

    Args:
        raw: Our World in Data's CO2 table: ``country``, ``iso_code``, ``year``, ``co2`` (Mt).
        country_regions: {ISO3: game region}.

    Returns:
        One row per region (and ``"World"``) and year, with ``co2_gt``. A region-year is
        present only if at least one of its countries has a figure.
    """
    countries = raw[raw["iso_code"].isin(country_regions) & raw["co2"].notna()]
    regional = countries.groupby([countries["iso_code"].map(country_regions), "year"])["co2"].sum()
    regional = regional.rename_axis(index=["region", "year"])
    world = raw[(raw["country"] == WORLD) & raw["co2"].notna()].set_index("year")["co2"]
    world.index = pd.MultiIndex.from_product([[WORLD], world.index], names=["region", "year"])
    return (pd.concat([regional, world]) * GT_PER_MT).rename("co2_gt").reset_index()


def hindcast(
    base: pymrio.IOSystem,
    inputs: WalkInputs,
    observed: pd.DataFrame,
    years: tuple[int, ...] = CHECKPOINT_YEARS,
    steps: tuple[str, ...] = STEPS,
) -> pd.DataFrame:
    """Build each checkpoint year once per step and tabulate modelled against observed CO2.

    Returns:
        One row per year and region (and ``"World"``), with a column ``<step>_gt`` holding
        CO2 with every step up to and including that one applied, and ``observed_gt``.
    """
    observed_by = observed.set_index(["region", "year"])["co2_gt"]

    def tabulate(year: int, runs: dict[str, dict[str, float]]) -> list[dict]:
        runs = {name: co2 | {WORLD: sum(co2.values())} for name, co2 in runs.items()}
        regions = next(iter(runs.values()))
        return [
            {"year": year, "region": region}
            | {f"{name}_gt": co2[region] for name, co2 in runs.items()}
            | {"observed_gt": observed_by.get((region, year))}
            for region in regions
        ]

    rows = tabulate(BASE_YEAR, dict.fromkeys(steps, production_co2_gt(base)))
    for year in years:
        runs = {
            step: production_co2_gt(walk_to(base, year, inputs, steps[: position + 1]))
            for position, step in enumerate(steps)
        }
        rows += tabulate(year, runs)
    return pd.DataFrame(rows)


def main() -> None:
    """Print the hindcast for the cached baseline."""
    if not OBSERVED_CO2_RAW.exists():
        raise SystemExit(f"observed CO2 download not found at {OBSERVED_CO2_RAW} — see data/README.md")
    base = pymrio.load_all(Path(load_config()["data"]["worlds_path"]) / BASELINE_NAME)
    observed = observed_co2_gt(pd.read_csv(OBSERVED_CO2_RAW), load_country_regions())

    results = hindcast(base, load_walk_inputs(), observed)
    results["gap_to_observed"] = results[f"{STEPS[-1]}_gt"] / results["observed_gt"] - 1.0
    pd.set_option("display.width", 220)
    print("CO2 in Gt, each column adding one step. The 2011 rows are the table as it stands.")
    print(results.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
