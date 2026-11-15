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
transport plus buildings in the record.

**The observed record is a local check, not an input.** It is the fossil CO2 by sector and
country of the EDGAR Community GHG database (European Commission, Joint Research Centre),
whose CO2 series is built on International Energy Agency data and is licensed CC BY-NC-ND
4.0. That licence does not pass this repo's test for committed data, so the file is read
from a local download and nothing derived from it is written to the repo. See
data/README.md.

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
from redworlds.jobs.prepare_electricity import REPO_ROOT, load_country_regions
from redworlds.jobs.walk_baseline import BASE_YEAR, load_walk_inputs, walk_to

SECTOR_CONCORDANCE = REPO_ROOT / "data" / "concordances" / "exiobase_to_emission_sector.csv"
EDGAR_RAW = REPO_ROOT / "data" / "edgar" / "EDGAR_2025_GHG_booklet_2025.xlsx"
EDGAR_SHEET: str = "GHG_by_sector_and_country"
# The last year of the record.
CHECK_YEAR: int = 2024
GT_PER_GG: float = 1e-6
GT_PER_MT: float = 1e-3

HOUSEHOLDS: str = "Households' own fuel"
POWER: str = "Power and heat"
INDUSTRY: str = "Industry"
FUEL_SUPPLY: str = "Fuel supply"
END_USE: str = "Transport, buildings and households"

# How the model's sectors and the record's sectors are grouped for the comparison.
MODEL_GROUPS: dict[str, str] = {
    "Power and heat": POWER,
    "Industry": INDUSTRY,
    "Fuel supply": FUEL_SUPPLY,
    "Transport": END_USE,
    "Buildings and services": END_USE,
    HOUSEHOLDS: END_USE,
}
OBSERVED_GROUPS: dict[str, str] = {
    "Power Industry": POWER,
    "Industrial Combustion": INDUSTRY,
    "Processes": INDUSTRY,
    "Fuel Exploitation": FUEL_SUPPLY,
    "Transport": END_USE,
    "Buildings": END_USE,
}


def load_sector_concordance(path: Path = SECTOR_CONCORDANCE) -> dict[str, str]:
    """Return {EXIOBASE product: emitting sector}."""
    table = pd.read_csv(path, comment="#")
    return dict(zip(table["exiobase_product"], table["emission_sector"], strict=True))


def model_co2_by_group(mrio: pymrio.IOSystem, product_sector: dict[str, str]) -> pd.Series:
    """Return modelled CO2 in Gt by region and comparison group.

    Industries are grouped by the sector of their product; households' own fuel joins the
    end-use group. Sectors outside ``MODEL_GROUPS`` (agriculture, waste) are left out.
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


def observed_co2_by_group(raw: pd.DataFrame, country_regions: dict[str, str], years: tuple[int, ...]) -> pd.DataFrame:
    """Return observed fossil CO2 in Gt by region and comparison group, one column per year.

    Args:
        raw: The record's sector sheet: ``Substance``, ``Sector``, ``EDGAR Country Code`` and
            one column per year, in Mt.
        country_regions: {ISO3: game region}. Rows for aggregates and for international
            aviation and shipping have no country code in it and are dropped.
        years: Years to return.
    """
    rows = raw[(raw["Substance"] == "CO2") & raw["EDGAR Country Code"].isin(country_regions)]
    rows = rows[rows["Sector"].isin(OBSERVED_GROUPS)]
    regions = rows["EDGAR Country Code"].map(country_regions).rename("region")
    groups = rows["Sector"].map(OBSERVED_GROUPS).rename("sector")
    return rows[list(years)].groupby([regions, groups]).sum() * GT_PER_MT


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
    if not EDGAR_RAW.exists():
        raise SystemExit(f"EDGAR download not found at {EDGAR_RAW} — see data/README.md")
    base = pymrio.load_all(Path(load_config()["data"]["worlds_path"]) / BASELINE_NAME)
    product_sector = load_sector_concordance()
    observed = observed_co2_by_group(
        pd.read_excel(EDGAR_RAW, sheet_name=EDGAR_SHEET), load_country_regions(), (BASE_YEAR, CHECK_YEAR)
    )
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
