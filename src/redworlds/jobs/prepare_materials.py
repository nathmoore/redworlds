"""Build the record of steel and cement made in each game region, from open country data.

A data-preparation job for the materials step of the baseline walk. It writes two small
committed tables:

  - ``data/baseline/material_history.csv``: by game region and year from 1900, tonnes of
    cement and crude steel made, CO2 from cement's chemistry, population, and income per head.
  - ``data/baseline/steel_2011.csv`` is read, not written: USGS's 2011 steel by country, the
    one year with no workbook, transcribed from the 2015 yearbook's Table 10 (a PDF).

**Cement** is Andrew's dataset (GCP-CEM, CC BY 4.0), 1900 to 2024, whole. **Steel** is the
USGS Minerals Yearbook (public domain), 2011 to 2023. USGS's country tables before 2011 are
not in a form a job can read, so steel before 2011 is *estimated*: each country's CO2 from
iron and steel (CEDS, CC BY 4.0) scaled to its 2011 tonnes, then every country scaled so that
the world's total is the one USGS publishes for the year. It is used for one thing, the stock
of steel standing in 2011. Before the 1990s it is rough: countries' steel was not equally
clean, and trade in steel is not in it.

**Income** is GDP from the Maddison Project Database 2023 (2011 dollars, purchasing power; CC BY
4.0) and **population** is Gapminder's and the UN's (CC BY), both as carried by Our World in
Data's CO2 dataset. No CO2 figure of that dataset is read here. Purchasing power is
used because the curve compares countries with each other.

``load_country_histories`` gives the same figures by country, for the fit
(``jobs/fit_materials.py``).

Run with ``just prepare-materials``. Get the raw files as described in data/README.md.

References:
  - docs/plans/03-research.md — R10, R11
"""

import re
from pathlib import Path

import openpyxl
import pandas as pd

from redworlds.jobs.prepare_electricity import (
    BASELINE_DATA,
    COUNTRY_CONCORDANCE,
    REPO_ROOT,
    load_country_regions,
    write_with_header,
)
from redworlds.jobs.prepare_sector_co2 import CEDS_RAW, iso3_codes

CEMENT_RAW = REPO_ROOT / "data" / "gcp_cement" / "1. annual_cement_production.csv"
CEMENT_CO2_RAW = REPO_ROOT / "data" / "gcp_cement" / "0. GCP-CEM.csv"
USGS_RAW = REPO_ROOT / "data" / "usgs"
# Newest last: a later edition's figure replaces an earlier one's.
STEEL_WORKBOOKS: tuple[str, ...] = (
    "myb1-2016-iron-steel.xlsx",
    "myb1-2019-iron-steel.xlsx",
    "myb1-2023-feste-ert.xlsx",
)
STEEL_SHEET: str = "T10"
WORLD_STEEL_WORKBOOK: str = "ds140-iron-steel-2021.xlsx"
OWID_RAW = REPO_ROOT / "data" / "owid" / "owid-co2-data.csv"
STEEL_2011 = BASELINE_DATA / "steel_2011.csv"
MATERIAL_HISTORY = BASELINE_DATA / "material_history.csv"

CEMENT: str = "cement"
STEEL: str = "steel"
CEMENT_PROCESS_CO2: str = "cement_process_co2"
STEEL_CO2: str = "steel_co2"
MINERALS_FUEL_CO2: str = "minerals_fuel_co2"
POPULATION: str = "population"
INCOME: str = "income"

FIRST_YEAR: int = 1900
STEEL_FIRST_YEAR: int = 2011
STEEL_LAST_YEAR: int = 2023
CEDS_STEEL_SECTORS: tuple[str, ...] = ("1A2a_Ind-Comb-Iron-steel", "2C1_Iron-steel-alloy-prod")
# Fuel burnt making cement, glass, brick and lime together: CEDS has cement's fuel no finer than this.
CEDS_MINERALS_SECTORS: tuple[str, ...] = ("1A2f_Ind-Comb-Non-metalic-minerals",)
KT_PER_MT: float = 1e3

# Andrew's codes for places the country table names otherwise. Codes of states that no longer
# exist are dropped: the dataset also carries their successors, taken back in time.
CEMENT_RENAMED: dict[str, str] = {"KSV": "XKX", "SDN (729)": "SDN", "YEM (887)": "YEM"}

# USGS's names (lower case) where they differ from the country table's.
USGS_NAMES: dict[str, str] = {
    "bosnia and herzegovina": "BIH",
    "bosnia and herzegovina, ingot production": "BIH",
    "burma": "MMR",
    "congo (kinshasa)": "COD",
    "czech republic": "CZE",
    "ethiopia, all from scrap": "ETH",
    "hong kong": "HKG",
    "korea, north": "PRK",
    "korea, republic of": "KOR",
    "macedonia": "MKD",
    "philippines": "PHL",
    "taiwan": "TWN",
    "tanzania": "TZA",
    "turkey": "TUR",
    "vietnam": "VNM",
}

HISTORY_HEADER = """\
Steel and cement made in each game region since 1900, with population and income per head:
what the materials step of the baseline walk reads for the record, and for the stock standing.
cement: Mt of cement. cement_process_co2: Mt of CO2 from cement's chemistry, not its fuel.
steel: Mt of crude steel. steel_co2: Mt of CO2 from making iron and steel, fuel and chemistry.
minerals_fuel_co2: Mt of CO2 from fuel burnt making cement, glass, brick and lime.
population: millions. income: GDP per head, 2011 international dollars.
Cement: Andrew, R. M. (2026), Global CO2 emissions from cement production, version 260526,
Zenodo, https://doi.org/10.5281/zenodo.20397304, CC BY 4.0.
Steel 2011-2023: U.S. Geological Survey, Minerals Yearbook, Iron and Steel, 2015, 2016, 2019
and 2023 editions, public domain. Steel before 2011 is an estimate (status provisional in the
sense of the ledger): each country's iron and steel CO2 (CEDS v_2025_03_18, Hoesly, Smith et
al. 2025, CC BY 4.0) scaled to its 2011 tonnes, and all countries to the world total of USGS
Data Series 140, public domain. It is read only for the stock standing in 2011.
steel_co2 and minerals_fuel_co2: CEDS v_2025_03_18, as above; they end in 2023.
Income: Bolt, J. and van Zanden, J. L., Maddison Project Database 2023, CC BY 4.0, to 2022.
Population: Gapminder v7 (CC BY 4.0) before 1950, UN World Population Prospects 2024 (CC BY
3.0 IGO) after. Both as carried in Our World in Data's CO2 dataset.
Written by redworlds.jobs.prepare_materials. Do not edit by hand; re-run the job."""


def country_codes(path: Path = COUNTRY_CONCORDANCE) -> dict[str, str]:
    """Return {country name in lower case: ISO3}, with USGS's own spellings added."""
    table = pd.read_csv(path, comment="#")
    return dict(zip(table["country"].str.lower(), table["iso3"], strict=True)) | USGS_NAMES


def usgs_country(name: str, codes: dict[str, str]) -> str | None:
    """Return the ISO3 code of a USGS row name, or None if it is not a country.

    The yearbook runs footnote numbers into the name ("Brazil5", "Bangladeshe, 2") and marks a
    wholly estimated row with a trailing "e".
    """
    plain = re.sub(r"(,?\s*\d+)+$", "", name.replace("’", "'")).strip().lower()
    return codes.get(plain) or (codes.get(plain[:-1]) if plain.endswith("e") else None)


def usgs_number(value: object) -> float | None:
    """Return a yearbook cell in thousand tonnes: "--" is zero; "NA" and blanks are None."""
    text = str(value).strip().replace(",", "") if value is not None else ""
    if text == "--":
        return 0.0
    try:
        return float(text)
    except ValueError:
        return None


def read_usgs_table(rows: list[tuple], codes: dict[str, str]) -> pd.Series:
    """Return thousand tonnes by (iso3, year) from the rows of one world-production sheet.

    Raises:
        ValueError: If the sheet has no row of years, or a row with figures names no known country.
    """
    years: dict[int, int] = {}
    figures: dict[tuple[str, int], float] = {}
    for row in rows:
        name = row[0]
        # The heading, repeated at each page break. A row of figures can look like years too (2,000 kt).
        if isinstance(name, str) and name.startswith("Country"):
            years = {i: int(str(v).strip()) for i, v in enumerate(row) if re.fullmatch(r"20\d\d", str(v).strip())}
            continue
        if not years or not isinstance(name, str):
            continue
        if name.strip().lower().startswith("total"):
            break
        values = {year: usgs_number(row[column]) for column, year in years.items()}
        if all(value is None for value in values.values()):
            continue
        iso3 = usgs_country(name, codes)
        if iso3 is None:
            raise ValueError(f"no country known for the USGS row {name!r}")
        figures |= {(iso3, year): value for year, value in values.items() if value is not None}
    if not years:
        raise ValueError("no row of years found in the USGS sheet")
    return pd.Series(figures, dtype=float)


def load_usgs_steel(folder: Path = USGS_RAW, steel_2011: Path = STEEL_2011) -> pd.DataFrame:
    """Return crude steel in Mt, years down and ISO3 across, 2011 to 2023; no row means none made."""
    first = pd.read_csv(steel_2011, comment="#").set_index("iso3")["thousand_tonnes"]
    figures = {(str(iso3), STEEL_FIRST_YEAR): float(value) for iso3, value in first.items()}
    codes = country_codes()
    for name in STEEL_WORKBOOKS:
        sheet = openpyxl.load_workbook(folder / name, read_only=True, data_only=True)[STEEL_SHEET]
        figures |= read_usgs_table(list(sheet.iter_rows(values_only=True)), codes).to_dict()
    wide = pd.Series(figures, dtype=float).unstack(0) / KT_PER_MT
    return wide.loc[STEEL_FIRST_YEAR:STEEL_LAST_YEAR].fillna(0.0)


def load_world_steel(folder: Path = USGS_RAW) -> pd.Series:
    """Return the world's crude steel in Mt by year (USGS Data Series 140).

    The steel series starts in 1943. The years before it follow the world's pig iron, at the
    ratio of steel to pig iron in the ten years where the two first overlap; the years before
    pig iron starts (1910) take its first figure. Under a tenth of what was made then still
    stands in 2011, so this moves the 2011 stock very little.
    """

    def world_column(sheet: str) -> pd.Series:
        table = pd.read_excel(folder / WORLD_STEEL_WORKBOOK, sheet_name=sheet, header=None)
        rows = table[pd.to_numeric(table.iloc[:, 0], errors="coerce").between(FIRST_YEAR, 2100)]
        tonnes = pd.to_numeric(rows.iloc[:, -1], errors="coerce")
        return pd.Series(tonnes.to_numpy(), index=rows.iloc[:, 0].astype(int).to_numpy()) / 1e6

    steel, iron = world_column("Steel"), world_column("Pig Iron")
    overlap = (steel / iron).dropna().iloc[:10].mean()
    return steel.fillna(iron * overlap).interpolate(limit_direction="both")


def estimate_early_steel(steel_co2: pd.DataFrame, steel: pd.DataFrame, world: pd.Series) -> pd.DataFrame:
    """Estimate each country's steel before the USGS record from its iron and steel CO2.

    Args:
        steel_co2: CO2 from iron and steel, years down and ISO3 across.
        steel: The USGS record in Mt, in the same shape, from ``STEEL_FIRST_YEAR``.
        world: The world's published total in Mt by year.

    Returns:
        Mt by country and year before ``STEEL_FIRST_YEAR``, summing to ``world`` in every year.
    """
    first = steel.loc[STEEL_FIRST_YEAR]
    makers = [c for c in steel if c in steel_co2 and first[c] > 0 and steel_co2.loc[STEEL_FIRST_YEAR, c] > 0]
    scaled = steel_co2[makers] * first[makers] / steel_co2.loc[STEEL_FIRST_YEAR, makers]
    early = scaled.loc[: STEEL_FIRST_YEAR - 1]
    return early.mul(world.reindex(early.index) / early.sum(axis=1), axis=0)


def load_ceds_co2(sectors: tuple[str, ...], path: Path = CEDS_RAW) -> pd.DataFrame:
    """Return CEDS's CO2 in Mt from the sectors named, years down and ISO3 across."""
    columns = [f"X{year}" for year in range(FIRST_YEAR, STEEL_LAST_YEAR + 1)]
    raw = pd.read_csv(path, usecols=["country", "sector", *columns])
    rows = raw[raw["sector"].isin(sectors)]
    wide = rows.groupby(iso3_codes(rows["country"]))[columns].sum().T
    wide.index = range(FIRST_YEAR, STEEL_LAST_YEAR + 1)
    return wide / KT_PER_MT


def load_country_histories() -> dict[str, pd.DataFrame]:
    """Return {variable: table by year and ISO3} for every variable of the history file.

    Income here is GDP in millions of dollars, so that countries can be summed; divide by
    population for income per head.
    """
    cement = pd.read_csv(CEMENT_RAW, index_col=0).apply(pd.to_numeric, errors="coerce")
    cement = cement.drop(columns=[new for new in CEMENT_RENAMED.values() if new in cement]).rename(
        columns=CEMENT_RENAMED
    )
    cement = cement.loc[FIRST_YEAR:].interpolate(limit_area="inside").fillna(0.0) / KT_PER_MT
    process = pd.read_csv(CEMENT_CO2_RAW).set_index("ISO").rename(index=CEMENT_RENAMED)
    process = process[[c for c in process if re.fullmatch(r"\d{4}", str(c))]].apply(pd.to_numeric, errors="coerce").T
    process.index = process.index.astype(int)
    process = process.loc[FIRST_YEAR:, ~process.columns.duplicated()].fillna(0.0) / KT_PER_MT
    record = load_usgs_steel()
    steel_co2 = load_ceds_co2(CEDS_STEEL_SECTORS)
    steel = pd.concat([estimate_early_steel(steel_co2, record, load_world_steel()), record]).fillna(0.0)
    people = pd.read_csv(OWID_RAW, usecols=["iso_code", "year", "population", "gdp"])
    people = people[people["year"] >= FIRST_YEAR].dropna(subset=["iso_code"])
    wide = people.pivot(index="year", columns="iso_code", values=["population", "gdp"])
    return {
        CEMENT: cement,
        CEMENT_PROCESS_CO2: process,
        STEEL: steel,
        STEEL_CO2: steel_co2,
        MINERALS_FUEL_CO2: load_ceds_co2(CEDS_MINERALS_SECTORS),
        POPULATION: wide["population"].interpolate(limit_direction="both") / 1e6,
        INCOME: wide["gdp"].interpolate(limit_area="inside") / 1e6,
    }


def regional_history(countries: dict[str, pd.DataFrame], country_regions: dict[str, str]) -> pd.DataFrame:
    """Sum country histories to game regions: one row per region and year, one column per variable.

    Income per head is taken over the countries with a GDP figure only, so a country without
    one does not pull its region's average down.
    """

    def by_region(table: pd.DataFrame) -> pd.Series:
        kept = table[[c for c in table if c in country_regions]]
        return kept.T.groupby(lambda iso3: country_regions[iso3]).sum(min_count=1).T.stack()

    counted = countries[POPULATION].where(countries[INCOME].notna())
    summed = (CEMENT, CEMENT_PROCESS_CO2, STEEL, STEEL_CO2, MINERALS_FUEL_CO2, POPULATION)
    columns = {name: by_region(countries[name]) for name in summed}
    columns[INCOME] = by_region(countries[INCOME]) / by_region(counted)
    table = pd.DataFrame(columns).rename_axis(index=["year", "region"]).reset_index()
    table[list(columns)] = table[list(columns)].round(3)
    table[INCOME] = table[INCOME].round(0)
    return table.sort_values(["region", "year"])[["region", "year", *columns]].reset_index(drop=True)


def load_material_history(path: Path = MATERIAL_HISTORY) -> pd.DataFrame:
    """Load the committed record by region and year."""
    return pd.read_csv(path, comment="#")


def main() -> None:
    """Rebuild data/baseline/material_history.csv from the raw downloads."""
    missing = [p for p in (CEMENT_RAW, CEMENT_CO2_RAW, USGS_RAW, OWID_RAW, CEDS_RAW) if not p.exists()]
    if missing:
        raise SystemExit(f"not found: {[str(path) for path in missing]} — see data/README.md")
    table = regional_history(load_country_histories(), load_country_regions())
    write_with_header(table, MATERIAL_HISTORY, HISTORY_HEADER)
    print(f"Wrote {MATERIAL_HISTORY} ({len(table)} rows)")
    print("World, Mt (population in millions):")
    print(table.groupby("year")[[CEMENT, STEEL, CEMENT_PROCESS_CO2, POPULATION]].sum(min_count=7).round(0).iloc[-15:])
    print("2023, by region:")
    print(table[table["year"] == STEEL_LAST_YEAR].to_string(index=False))


if __name__ == "__main__":
    main()
