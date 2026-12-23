"""Turn CEDS's CO2 by country and sector into the walk's record of CO2 by sector group and region.

A data-preparation job for the baseline walk (docs/design/baseline_walk.md). It reads the
CEDS file of CO2 by country and sector (Hoesly, Smith et al. 2025, release v_2025_03_18,
CC BY 4.0), sums sectors into the groups of ``data/concordances/ceds_to_emission_sector.csv``
and countries into the seven game regions, and writes one small committed table:

  - ``data/baseline/sector_co2.csv`` — Mt of CO2 by game region, sector group and year,
    2011-2023. International aviation and shipping are world-only rows (region ``World``),
    because CEDS gives them for the world only.

It is what the sector check (``jobs/hindcast_sectors.py``) compares the walk against, and
what the crude intensity step (``jobs/fit_intensity.py``) is fitted on.

**Countries.** CEDS codes are lower-case ISO3; Kosovo is carried as ``srb (kosovo)`` and is
renamed. Countries CEDS has and the walk's country table lacks (Bermuda, Gibraltar and a
few other small territories, about 5 Mt a year in all) are dropped and the amount printed.
Nauru and Palestine have no CEDS row.

Run with ``just prepare-sector-co2``. Get the raw file as described in data/README.md.
"""

from collections.abc import Mapping
from pathlib import Path

import pandas as pd

from redworlds.jobs.prepare_electricity import BASELINE_DATA, REPO_ROOT, load_country_regions, write_with_header

CEDS_RAW = REPO_ROOT / "data" / "ceds" / "CO2_CEDS_estimates_by_country_sector_v_2025_03_18.csv"
CEDS_CONCORDANCE = REPO_ROOT / "data" / "concordances" / "ceds_to_emission_sector.csv"
SECTOR_CO2 = BASELINE_DATA / "sector_co2.csv"

FIRST_YEAR: int = 2011
LAST_YEAR: int = 2023
KT_PER_MT: float = 1e3

# The record's sector groups, as named in the concordance.
POWER_AND_HEAT: str = "Power and heat"
HEAT_PLANTS: str = "Heat plants"
INDUSTRY_FUEL: str = "Industry, fuel use"
INDUSTRY_PROCESSES: str = "Industry, processes"
FUEL_SUPPLY: str = "Fuel supply"
ROAD: str = "Road transport"
TRANSPORT: str = "Transport"  # rail, pipelines and off-road transport
AVIATION: str = "Aviation"  # domestic flights; the international ones are a world-only row
SHIPPING: str = "Shipping"  # domestic; the international is a world-only row
BUILDINGS: str = "Buildings"
AGRICULTURE: str = "Agriculture"
WASTE: str = "Waste"
INTERNATIONAL_AVIATION: str = "International aviation"
INTERNATIONAL_SHIPPING: str = "International shipping"
NOT_COUNTED: str = "Not counted"
WORLD_ONLY_GROUPS: tuple[str, ...] = (INTERNATIONAL_AVIATION, INTERNATIONAL_SHIPPING)

# CEDS's country column: the world-only row, and its one code that is not ISO3.
CEDS_WORLD_ROW: str = "global"
CEDS_RENAMED: dict[str, str] = {"srb (kosovo)": "XKX"}
WORLD: str = "World"

SECTOR_CO2_HEADER: str = """\
Fossil and industrial CO2 by game region, sector group and year, in Mt: the record the
baseline walk's sector check is set against and the crude intensity step is fitted on.
Sector groups are those of data/concordances/ceds_to_emission_sector.csv. International
aviation and shipping are given for the world only (region World). Coal-seam fires
(0.05 Gt a year) are not counted.
Derived from CEDS, release v_2025_03_18: Hoesly, R., Smith, S. J., et al. (2025),
CEDS v_2025_03_18 Aggregate Data, Zenodo, https://doi.org/10.5281/zenodo.15059443,
CC BY 4.0, file CO2_CEDS_estimates_by_country_sector_v_2025_03_18.csv, by
redworlds.jobs.prepare_sector_co2. Do not edit by hand; re-run the job."""


def load_ceds_concordance(path: Path = CEDS_CONCORDANCE) -> dict[str, str]:
    """Return {CEDS sector: sector group}."""
    table = pd.read_csv(path, comment="#")
    return dict(zip(table["ceds_sector"], table["sector_group"], strict=True))


def iso3_codes(ceds_countries: pd.Series) -> pd.Series:
    """Turn CEDS's country column into ISO3 codes; the world-only row keeps its name."""
    codes = ceds_countries.replace(CEDS_RENAMED)
    return codes.where(codes == CEDS_WORLD_ROW, codes.str.upper())


def year_columns(years: range) -> list[str]:
    """CEDS's column names for the years asked for (``X2011`` and so on)."""
    return [f"X{year}" for year in years]


def grouped_rows(raw: pd.DataFrame, sector_groups: Mapping[str, str]) -> pd.DataFrame:
    """Attach ISO3 code and sector group to every CEDS row; drop the groups not counted.

    Raises:
        ValueError: If a CEDS sector has no row in the concordance.
    """
    unmapped = sorted(set(raw["sector"]) - set(sector_groups))
    if unmapped:
        raise ValueError(f"CEDS sectors missing from {CEDS_CONCORDANCE.name}: {unmapped}")
    rows = raw.assign(iso3=iso3_codes(raw["country"]), sector_group=raw["sector"].map(sector_groups))
    return rows[rows["sector_group"] != NOT_COUNTED]


def regional_sector_co2(
    raw: pd.DataFrame,
    sector_groups: Mapping[str, str],
    country_regions: Mapping[str, str],
    years: range = range(FIRST_YEAR, LAST_YEAR + 1),
) -> pd.DataFrame:
    """Sum CEDS's CO2 into game regions and sector groups.

    Args:
        raw: The CEDS table: ``country``, ``sector`` and one ``X<year>`` column per year,
            in kilotonnes of CO2.
        sector_groups: {CEDS sector: group}, from :func:`load_ceds_concordance`.
        country_regions: {ISO3: game region}. Countries not in it are dropped.
        years: The years to keep.

    Returns:
        One row per region, group and year, with ``co2_mt``. The world-only groups appear
        once, under region ``World``.
    """
    rows = grouped_rows(raw, sector_groups)
    world_row = rows["iso3"] == CEDS_WORLD_ROW
    # CEDS gives country rows for the international groups too, all zero; they are left out.
    countries = rows[~world_row & rows["iso3"].isin(country_regions) & ~rows["sector_group"].isin(WORLD_ONLY_GROUPS)]
    world_only = rows[world_row & rows["sector_group"].isin(WORLD_ONLY_GROUPS)]
    columns = year_columns(years)
    regional = countries.groupby([countries["iso3"].map(country_regions), "sector_group"])[columns].sum()
    regional.index = regional.index.set_names(["region", "sector_group"])
    international = world_only.groupby([pd.Series(WORLD, index=world_only.index, name="region"), "sector_group"])
    table = pd.concat([regional, international[columns].sum()])
    table.columns = list(years)
    long = table.stack().rename("co2_mt").rename_axis(index=["region", "sector_group", "year"]).reset_index()
    long["co2_mt"] = (long["co2_mt"] / KT_PER_MT).round(3)
    return long


def dropped_co2_mt(
    raw: pd.DataFrame, sector_groups: Mapping[str, str], country_regions: Mapping[str, str], year: int
) -> float:
    """Mt of counted CO2 in ``year`` from CEDS countries the walk's country table lacks."""
    rows = grouped_rows(raw, sector_groups)
    dropped = rows[(rows["iso3"] != CEDS_WORLD_ROW) & ~rows["iso3"].isin(country_regions)]
    return float(dropped[f"X{year}"].sum()) / KT_PER_MT


def load_ceds(path: Path = CEDS_RAW, years: range = range(FIRST_YEAR, LAST_YEAR + 1)) -> pd.DataFrame:
    """Read the raw CEDS file, keeping the country, the sector and the years asked for."""
    return pd.read_csv(path, usecols=["country", "sector", *year_columns(years)])


def load_sector_co2(path: Path = SECTOR_CO2) -> pd.DataFrame:
    """Load the committed record of CO2 by region, sector group and year."""
    return pd.read_csv(path, comment="#")


def record_by_region(sector_co2: pd.DataFrame, group: str) -> pd.DataFrame:
    """Return one sector group's CO2 in Mt by year (down) and region (across)."""
    return sector_co2[sector_co2["sector_group"] == group].pivot(index="year", columns="region", values="co2_mt")


def main() -> None:
    """Rebuild data/baseline/sector_co2.csv from the raw CEDS file."""
    if not CEDS_RAW.exists():
        raise SystemExit(f"CEDS file not found at {CEDS_RAW} — see data/README.md")
    raw = load_ceds(CEDS_RAW)
    sector_groups = load_ceds_concordance()
    country_regions = load_country_regions()
    table = regional_sector_co2(raw, sector_groups, country_regions)
    write_with_header(table, SECTOR_CO2, SECTOR_CO2_HEADER)

    world = table.groupby(["year", "sector_group"])["co2_mt"].sum().unstack() / KT_PER_MT
    pd.set_option("display.width", 220)
    print(f"Wrote {SECTOR_CO2} ({len(table)} rows)")
    print("World CO2 by sector group, Gt:")
    print(world.loc[[FIRST_YEAR, 2019, LAST_YEAR]].round(2).T.to_string())
    print(f"World total, Gt: {world.sum(axis=1).loc[[FIRST_YEAR, 2019, LAST_YEAR]].round(2).to_dict()}")
    dropped = dropped_co2_mt(raw, sector_groups, country_regions, LAST_YEAR)
    print(f"Dropped: {dropped:.1f} Mt in {LAST_YEAR} from countries outside the walk's country table")


if __name__ == "__main__":
    main()
