"""Where the hindcast's gap sits: modelled against observed CO2 by sector and region.

``jobs/hindcast_walk.py`` says how far the walk is from observed CO2 in total. This job says
in which sectors. It builds the last year the sector record covers with every built step,
groups the model's emissions by the sector that emits them, and sets the change since the
base year beside the observed change.

**Change is compared, not level.** The table's sectors and an inventory's sectors do not
line up at the edges: a manufacturer's own lorries are industry in the table and transport
in an inventory, and households' own fuel is one row in the table and split between
transport and buildings in an inventory. So a level can differ for reasons that have nothing
to do with the walk. A change of each side against its own base year is comparable.

Two groups are compared jointly for that reason: *transport, buildings and households* is
transport services, trade and services, and households' own fuel in the model, against
transport plus buildings in the record. Industry is compared whole: the record splits fuel
use from process CO2 (cement and the like), the table cannot. Agriculture is the model's
farm, forestry and fishing products against the record's fuel burnt on farms and boats;
waste is the model's waste treatment against the record's waste incineration. Both are
small, and the model's figure for each is the larger.

**The observed record** is ``data/baseline/sector_co2.csv``: CEDS's fossil and industrial
CO2 by country and sector (release v_2025_03_18, CC BY 4.0), summed into game regions and
sector groups by ``jobs/prepare_sector_co2.py``. It is committed, so the check runs on a
fresh clone. It ends in 2023. International aviation and shipping are given for the world
only and are left out of the comparison, though the model's air and sea transport carry
them; coal-seam fires are not counted.

Run with ``just hindcast-sectors``.

References:
  - docs/design/baseline_walk.md — "Checking the walk"
  - docs/plans/03-baseline-walk.md — the scoreboard; earlier results in 03-history.md
"""

from pathlib import Path

import pandas as pd
import pymrio

from redworlds.config import load_config
from redworlds.engine.io_tables import CO2_STRESSOR, GHG_EXTENSION
from redworlds.jobs.build_baseline import BASELINE_NAME
from redworlds.jobs.prepare_sector_co2 import LAST_YEAR, load_sector_co2
from redworlds.jobs.sector_groups import (
    END_USE,
    FUEL_SUPPLY,
    HOUSEHOLDS,
    INDUSTRY,
    MODEL_GROUPS,
    OBSERVED_GROUPS,
    POWER,
    SECTOR_CONCORDANCE,
    load_sector_concordance,
)
from redworlds.jobs.walk_baseline import BASE_YEAR, load_walk_inputs, walk_to

# The groups and the concordance loader live in jobs/sector_groups.py, so the walk can read
# them without importing this job. They stay importable from here for existing callers.
__all__ = [
    "CHECK_YEAR",
    "END_USE",
    "FUEL_SUPPLY",
    "HOUSEHOLDS",
    "INDUSTRY",
    "MODEL_GROUPS",
    "OBSERVED_GROUPS",
    "POWER",
    "SECTOR_CONCORDANCE",
    "compare",
    "load_sector_concordance",
    "model_co2_by_group",
    "observed_co2_by_group",
]

# The last year of the record.
CHECK_YEAR: int = LAST_YEAR
GT_PER_GG: float = 1e-6
GT_PER_MT: float = 1e-3


def model_co2_by_group(mrio: pymrio.IOSystem, product_sector: dict[str, str]) -> pd.Series:
    """Return modelled CO2 in Gt by region and comparison group.

    Industries are grouped by the sector of their product; households' own fuel joins the
    end-use group.
    """
    account = getattr(mrio, GHG_EXTENSION)
    industry = account.F.loc[CO2_STRESSOR]
    regions = industry.index.get_level_values(0)
    groups = industry.index.get_level_values(1).map(product_sector).map(MODEL_GROUPS)
    by_group = industry.groupby([regions, groups]).sum()
    households = account.F_Y.loc[CO2_STRESSOR].groupby(level=0).sum()
    households.index = pd.MultiIndex.from_product([households.index, [END_USE]])
    combined = pd.concat([by_group, households]).groupby(level=[0, 1]).sum() * GT_PER_GG
    return combined.rename_axis(index=["region", "sector"])


def observed_co2_by_group(record: pd.DataFrame, years: tuple[int, ...]) -> pd.DataFrame:
    """Return observed CO2 in Gt by region and comparison group, one column per year.

    Args:
        record: The committed sector record (``data/baseline/sector_co2.csv``): ``region``,
            ``sector_group``, ``year`` and ``co2_mt``. Groups outside ``OBSERVED_GROUPS``
            (the world-only international rows) are dropped.
        years: Years to return.
    """
    rows = record[record["sector_group"].isin(OBSERVED_GROUPS) & record["year"].isin(years)]
    groups = rows["sector_group"].map(OBSERVED_GROUPS).rename("sector")
    wide = rows.groupby([rows["region"], groups, rows["year"]])["co2_mt"].sum().unstack("year")
    return wide.reindex(columns=list(years)) * GT_PER_MT


def compare(model_base: pd.Series, model_year: pd.Series, observed: pd.DataFrame, year: int) -> pd.DataFrame:
    """Set modelled and observed change side by side, by region and group.

    Returns:
        One row per region and group: each side's level in the base year and in ``year``,
        its relative change, and ``excess_gt``: how much lower the model's ``year`` figure
        would be had its change matched the observed one.
    """
    table = pd.DataFrame(
        {
            "model_base_gt": model_base,
            "model_gt": model_year,
            "observed_base_gt": observed[BASE_YEAR],
            "observed_gt": observed[year],
        }
    ).dropna()
    table["model_change"] = table["model_gt"] / table["model_base_gt"] - 1.0
    table["observed_change"] = table["observed_gt"] / table["observed_base_gt"] - 1.0
    table["excess_gt"] = table["model_gt"] - table["model_base_gt"] * (1.0 + table["observed_change"])
    return table.reset_index()


def main() -> None:
    """Print the sector comparison for the cached baseline."""
    base = pymrio.load_all(Path(load_config()["data"]["worlds_path"]) / BASELINE_NAME)
    product_sector = load_sector_concordance()
    observed = observed_co2_by_group(load_sector_co2(), (BASE_YEAR, CHECK_YEAR))
    world = walk_to(base, CHECK_YEAR, load_walk_inputs())
    table = compare(
        model_co2_by_group(base, product_sector), model_co2_by_group(world, product_sector), observed, CHECK_YEAR
    )

    pd.set_option("display.width", 220)
    print(f"CO2 in Gt, {BASE_YEAR} to {CHECK_YEAR}, with every built step. Compare the changes, not the levels.")
    print(table.round(3).to_string(index=False))
    by_sector = table.groupby("sector")[["model_base_gt", "model_gt", "observed_base_gt", "observed_gt", "excess_gt"]]
    print("\nAll regions:")
    print(by_sector.sum().round(2).to_string())
    print(f"\nModel above its observed change, all sectors: {table['excess_gt'].sum():.1f} Gt")


if __name__ == "__main__":
    main()
