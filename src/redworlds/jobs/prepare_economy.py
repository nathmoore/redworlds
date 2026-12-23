"""Build the economy-size step's inputs: real GDP and population by country, 2011 to 2100.

A data-preparation job for the baseline walk (docs/design/baseline_walk.md). The walk sums
countries into the seven game regions when it loads the table (``load_economy``); the
economy-size step then scales each region's final demand by the ratio of its GDP in the
target year to its GDP in the base year.

**2011 to 2025, yearly: the record.** World Bank World Development Indicators, real GDP
(constant 2015 US$) and population, per country (CC BY 4.0). A country with no figure for
a year carries its most recent earlier figure forward for at most ``CARRY_FORWARD_YEARS``
years, and that row is marked ``provisional``. Taiwan has no World Bank series and has no
rows, so it is absent from both ends of Mainland East Asia's growth ratio.

**2030 to 2100, five-yearly: SSP2.** Every forward figure is the World Bank's 2025 level
times a published path's growth from 2025, so there is no jump at the seam.

- *Population*: KC (2026), the 2025-rebased SSP2 projections (CC BY 4.0). A territory the
  file does not list takes the growth of the rest of its game region.
- *GDP, committed fallback*: IEA WEO 2026 Table 2.1 (p. 115), regional growth rates for
  2025-2035 and 2035-2050. A country takes the rate of its named row, or the growth of its
  IEA region less the named rows. After 2050, income per head grows ``INCOME_GROWTH_AFTER_OUTLOOK``
  a year (Medium's world rate, Van Vuuren et al. 2026) on KC's population: ``placeholder``.
- *GDP, fetched*: the OECD's long-term scenarios (EO117), case ``BAU1``, potential GDP
  (``GDPVTRD``). The OECD file is not redistributed, so the table built from it is written
  to the gitignored ``OECD_GDP_TABLE`` and replaces the fallback's GDP rows on load. A
  country the file does not name takes the growth of its OECD region less the countries
  the file names there.

Run with ``just prepare-economy``. Get the raw files as described in data/README.md.
"""

import json
from collections.abc import Mapping
from pathlib import Path

import country_converter as coco
import pandas as pd

from redworlds.jobs.prepare_electricity import (
    BASELINE_DATA,
    COUNTRY_CONCORDANCE,
    REPO_ROOT,
    carry_forward,
    load_country_regions,
    write_with_header,
)

WORLD_BANK_RAW = REPO_ROOT / "data" / "worldbank"
KC_RAW = REPO_ROOT / "data" / "kc" / "PROJresult_AGE_SSP2y2025_V01.csv"
OECD_RAW = REPO_ROOT / "data" / "oecd" / "ltb.csv"
# Built from the OECD file when it has been fetched; gitignored, never committed.
OECD_GDP_TABLE = REPO_ROOT / "data" / "oecd" / "economy_gdp.csv"
ECONOMY_TABLE = BASELINE_DATA / "economy.csv"
GROWTH_OUTLOOK = BASELINE_DATA / "gdp_growth_outlook.csv"
OUTLOOK_REGIONS = REPO_ROOT / "data" / "concordances" / "country_to_outlook_region.csv"

# {EXIOBASE block: {game region: share}}
type BlockShares = dict[str, dict[str, float]]

STEP: str = "economy"
FIRST_YEAR: int = 2011
LAST_YEAR: int = 2025
FORWARD_YEARS: tuple[int, ...] = tuple(range(2030, 2101, 5))
CARRY_FORWARD_YEARS: int = 2

OUTLOOK_BASE_YEAR: int = 2025
OUTLOOK_LAST_YEAR: int = 2050
# Medium's world GDP per head, 2050-2100, marker run (IMAGE 3.4): +1.6% a year.
INCOME_GROWTH_AFTER_OUTLOOK: float = 0.016

# A region less its named members, below this share of the region, takes the region's path.
MIN_REMAINDER_SHARE: float = 0.01

OECD_SCENARIO: str = "BAU1"
OECD_MEASURE: str = "GDPVTRD"

GDP_SOURCE_FETCHED: str = "OECD EO117 BAU1 (fetched)"
GDP_SOURCE_FALLBACK: str = "IEA WEO 2026 Table 2.1 (fallback)"

# {ledger variable: (World Bank indicator code, unit, matching IPCC scenario variable)}
INDICATORS: dict[str, tuple[str, str, str]] = {
    "GDP": ("NY.GDP.MKTP.KD", "constant 2015 US$", "GDP|MER"),
    "Population": ("SP.POP.TOTL", "people", "Population"),
}
LICENCE: str = "CC BY 4.0"
OECD_LICENCE: str = "OECD terms; not redistributed"

LEDGER_COLUMNS: list[str] = [
    "step",
    "country",
    "year",
    "variable",
    "value",
    "unit",
    "ipcc_variable",
    "status",
    "kind",
    "tier",
    "source",
    "licence",
]


# --- The record, 2011 to 2025 ------------------------------------------------------------


def load_indicator(path: Path) -> pd.DataFrame:
    """Read one World Bank API download as rows of ``iso3``, ``year`` and ``value``."""
    _, records = json.loads(path.read_text())
    rows = [
        {"iso3": record["countryiso3code"], "year": int(record["date"]), "value": record["value"]}
        for record in records
        if record["countryiso3code"] and record["value"] is not None
    ]
    return pd.DataFrame(rows)


def country_series(
    indicator: pd.DataFrame,
    countries: Mapping[str, str],
    first_year: int = FIRST_YEAR,
    last_year: int = LAST_YEAR,
    carry_forward_years: int = CARRY_FORWARD_YEARS,
) -> pd.DataFrame:
    """Keep the mapped countries of one indicator and fill short gaps forward.

    Matching by ISO3 code also drops the World Bank's regional and income-group aggregates.

    Returns:
        Rows of ``iso3``, ``year``, ``value`` and ``carried`` (True where the figure was
        carried forward from an earlier year). A country-year with no figure has no row.
    """
    mapped = indicator[indicator["iso3"].isin(list(countries))]
    wide = mapped.pivot_table(index="iso3", columns="year", values="value")
    wide = wide.reindex(columns=range(first_year - carry_forward_years, last_year + 1))
    filled, carried = carry_forward(wide, carry_forward_years)

    long = filled.stack().dropna().rename("value").to_frame()
    long["carried"] = carried.stack().reindex(long.index).astype(bool)
    long = long.rename_axis(index=["iso3", "year"]).reset_index()
    return long[long["year"] >= first_year].reset_index(drop=True)


def level_in(series: pd.DataFrame, year: int) -> pd.Series:
    """Return {iso3: value} for one year of a ``country_series`` frame."""
    return series[series["year"] == year].set_index("iso3")["value"]


def ledger_rows(values: pd.DataFrame, variable: str, tier: str, licence: str = LICENCE) -> pd.DataFrame:
    """Shape rows of ``iso3``, ``year``, ``value``, ``status`` and ``source`` as ledger rows."""
    _, unit, ipcc_variable = INDICATORS[variable]
    return pd.DataFrame(
        {
            "step": STEP,
            "country": values["iso3"].to_numpy(),
            "year": values["year"].astype(int).to_numpy(),
            "variable": variable,
            "value": values["value"].round().astype("int64").to_numpy(),
            "unit": unit,
            "ipcc_variable": ipcc_variable,
            "status": values["status"].to_numpy(),
            "kind": "background",
            "tier": tier,
            "source": values["source"].to_numpy(),
            "licence": licence,
        },
        columns=LEDGER_COLUMNS,
    )


def observed_rows(series: pd.DataFrame, variable: str) -> pd.DataFrame:
    """Ledger rows for the record: ``provisional`` where a figure was carried forward."""
    code, _, _ = INDICATORS[variable]
    values = series.assign(
        status=series["carried"].map({True: "provisional", False: "ready"}),
        source=f"World Bank WDI {code}",
    )
    return ledger_rows(values, variable, tier="committed")


# --- Paths after 2025 ---------------------------------------------------------------------


def rebase(levels: pd.Series, paths: pd.DataFrame, base_year: int = LAST_YEAR) -> pd.DataFrame:
    """Return each country's ``levels`` value grown along its path from ``base_year``.

    Args:
        levels: {iso3: value in ``base_year``}, the level kept at the seam.
        paths: Country by year, any scale; only growth from ``base_year`` is used.

    Returns:
        Country by year, for the countries in both.
    """
    countries = levels.index.intersection(paths.index)
    growth = paths.loc[countries].div(paths.loc[countries, base_year], axis="index")
    return growth.mul(levels.loc[countries], axis="index")


def group_growth(levels: pd.DataFrame, group_of: Mapping[str, str], base_year: int = LAST_YEAR) -> pd.DataFrame:
    """Return group by year: each group's summed level over its level in ``base_year``."""
    totals = levels.groupby(levels.index.map(group_of)).sum()
    return totals.div(totals[base_year], axis="index")


def wide_to_rows(wide: pd.DataFrame, years: tuple[int, ...], status: str, source: Mapping[str, str]) -> pd.DataFrame:
    """Turn a country-by-year table into rows of ``iso3``, ``year``, ``value``, ``status``, ``source``."""
    long = wide[list(years)].stack().dropna().rename("value").rename_axis(index=["iso3", "year"]).reset_index()
    long["status"] = status
    long["source"] = long["iso3"].map(source)
    return long


def kc_country_population(raw: pd.DataFrame) -> pd.DataFrame:
    """Sum KC's SSP2 file to people by country (ISO3) and year.

    The file's ``region`` code is ``reg`` plus the ISO 3166-1 numeric code. Its own rules
    (KC 2026, README): keep ``region_level == "country"`` and drop ``agest == -5``, a
    placeholder for the newborn that would double count. ``pop`` is in thousands.
    """
    countries = raw[(raw["region_level"] == "country") & (raw["agest"] != -5)]
    totals = countries.groupby(["region", "Time"])["pop"].sum().unstack("Time") * 1000.0
    numeric_codes = [int(code.removeprefix("reg")) for code in totals.index]
    iso3 = coco.CountryConverter().pandas_convert(pd.Series(numeric_codes), src="ISOnumeric", to="ISO3")
    totals.index = pd.Index(iso3.to_list(), name="iso3")
    totals.columns = totals.columns.astype(int)
    return totals


def population_forward(
    kc: pd.DataFrame,
    levels_2025: pd.Series,
    country_regions: Mapping[str, str],
    years: tuple[int, ...] = FORWARD_YEARS,
) -> pd.DataFrame:
    """Population after 2025: KC's growth on the World Bank's 2025 level.

    A country with a 2025 level and no KC row takes the growth of the KC countries of its
    game region, and is marked ``provisional``.

    Returns:
        Rows of ``iso3``, ``year``, ``value``, ``status`` and ``source``.
    """
    rebased = rebase(levels_2025, kc)
    missing = levels_2025.index.difference(rebased.index)
    region_growth = group_growth(rebased, country_regions)
    borrowed = region_growth.loc[[country_regions[iso3] for iso3 in missing]].set_axis(missing)
    borrowed = borrowed.mul(levels_2025.loc[missing], axis="index")

    own = wide_to_rows(rebased, years, "ready", dict.fromkeys(rebased.index, "KC 2026 SSP2, rebased to WB 2025"))
    rest = wide_to_rows(borrowed, years, "provisional", dict.fromkeys(missing, "KC 2026 SSP2, growth of game region"))
    return pd.concat([own, rest], ignore_index=True)


def compound_path(periods: pd.DataFrame, years: list[int]) -> pd.Series:
    """Return the growth index (1 at the first period's start) at each year.

    Args:
        periods: Rows of ``start_year``, ``end_year``, ``annual_growth_percent``, in order.
        years: Years within the periods.
    """
    start = int(periods["start_year"].min())
    index = {}
    for year in years:
        factor = 1.0
        for first, last, percent in zip(
            periods["start_year"], periods["end_year"], periods["annual_growth_percent"], strict=True
        ):
            overlap = max(0, min(year, int(last)) - max(start, int(first)))
            factor *= (1.0 + float(percent) / 100.0) ** overlap
        index[year] = factor
    return pd.Series(index)


def remainder_path(total: pd.Series, named: pd.Series) -> pd.Series:
    """Growth index (1 in the first year) of a region less its named members.

    Where the remainder is under ``MIN_REMAINDER_SHARE`` of the region in the first year
    (the region is all but its named members), it is too small to carry a path of its own
    and the region's path is returned instead.
    """
    remainder = total - named
    if remainder.iloc[0] < MIN_REMAINDER_SHARE * total.iloc[0]:
        return total / total.iloc[0]
    return remainder / remainder.iloc[0]


def outlook_country_paths(
    outlook: pd.DataFrame, regions: pd.DataFrame, levels: pd.Series, years: list[int]
) -> tuple[pd.DataFrame, dict[str, str]]:
    """Each country's growth index from the IEA's regional rates (WEO 2026 Table 2.1).

    A country in a named row (a country or group shown on the page) takes that row's rate.
    Every other country takes the growth of its region's *remainder*: the region less its
    named rows, each weighted by its level in the outlook's base year.

    Args:
        outlook: Rows of ``outlook_row``, ``start_year``, ``end_year``, ``annual_growth_percent``.
        regions: Rows of ``iso3``, ``iea_region``, ``iea_named_row`` ("" where none).
        levels: {iso3: GDP in the outlook's base year}; countries absent count as zero.
        years: Years to return, the base year first.

    Returns:
        Country by year (1 in the base year), and {iso3: the row its path came from}.
    """
    row_paths = {row: compound_path(periods, years) for row, periods in outlook.groupby("outlook_row")}
    paths: dict[str, pd.Series] = {}
    source: dict[str, str] = {}
    for region, members in regions.groupby("iea_region"):
        member_levels = levels.reindex(members["iso3"]).fillna(0.0).to_numpy()
        named_levels = pd.Series(member_levels, index=members["iea_named_row"].to_numpy()).groupby(level=0).sum()
        total = row_paths[region] * named_levels.sum()
        named = sum(
            (row_paths[row] * level for row, level in named_levels.drop("", errors="ignore").items()), 0.0 * total
        )
        remainder = remainder_path(total, named)
        for iso3, row in zip(members["iso3"], members["iea_named_row"], strict=True):
            paths[iso3] = row_paths[row] if row else remainder
            source[iso3] = row if row else f"{region} less named rows"
    return pd.DataFrame(paths).T, source


def extend_by_income_per_head(
    gdp: pd.DataFrame, population: pd.DataFrame, from_year: int, years: list[int], rate: float
) -> pd.DataFrame:
    """GDP after ``from_year``: GDP per head grows at ``rate`` a year on the given population."""
    countries = gdp.index.intersection(population.index)
    people = population.loc[countries]
    per_head = gdp.loc[countries, from_year] / people[from_year]
    return pd.DataFrame(
        {year: per_head * (1.0 + rate) ** (year - from_year) * people[year] for year in years}, index=countries
    )


def fallback_gdp_forward(
    outlook: pd.DataFrame,
    regions: pd.DataFrame,
    levels_base: pd.Series,
    levels_2025: pd.Series,
    population: pd.DataFrame,
) -> pd.DataFrame:
    """GDP after 2025 from the committed fallback: the IEA's rates to 2050, then income per head.

    Args:
        levels_base: {iso3: World Bank GDP in ``OUTLOOK_BASE_YEAR``}, the remainder weights.
        levels_2025: {iso3: World Bank GDP in 2025}, the level kept at the seam.
        population: Country by year, after 2025 (from ``population_forward``).

    Returns:
        Rows of ``iso3``, ``year``, ``value``, ``status`` and ``source``.
    """
    to_outlook_end = [year for year in FORWARD_YEARS if year <= OUTLOOK_LAST_YEAR]
    after = [year for year in FORWARD_YEARS if year > OUTLOOK_LAST_YEAR]
    path_years = sorted({OUTLOOK_BASE_YEAR, LAST_YEAR, *to_outlook_end})
    paths, row_of = outlook_country_paths(outlook, regions, levels_base, path_years)
    gdp = rebase(levels_2025, paths)
    extended = extend_by_income_per_head(gdp, population, OUTLOOK_LAST_YEAR, after, INCOME_GROWTH_AFTER_OUTLOOK)

    to_2050 = wide_to_rows(
        gdp, tuple(to_outlook_end), "provisional", {c: f"IEA WEO 2026 T2.1: {r}" for c, r in row_of.items()}
    )
    after_2050 = wide_to_rows(
        extended, tuple(after), "placeholder", dict.fromkeys(extended.index, "1.6%/yr GDP per head x KC 2026 pop")
    )
    return pd.concat([to_2050, after_2050], ignore_index=True)


def oecd_country_paths(oecd: pd.DataFrame, oecd_region_of: Mapping[str, str]) -> tuple[pd.DataFrame, set[str]]:
    """Each country's GDP path from the OECD's long-term scenarios.

    A country the file names keeps its own path. Every other country takes its OECD
    region's remainder: the region's total less the countries the file names in it.

    Args:
        oecd: Rows of ``REF_AREA``, ``TIME_PERIOD``, ``OBS_VALUE``, one measure and scenario.
        oecd_region_of: {iso3: OECD region code}.

    Returns:
        Country by year (the OECD's own scale), and the set of countries with their own path.
    """
    wide = oecd.pivot(index="REF_AREA", columns="TIME_PERIOD", values="OBS_VALUE")
    wide.columns = wide.columns.astype(int)
    own = {iso3 for iso3 in oecd_region_of if iso3 in wide.index}
    remainders = {}
    for region in set(oecd_region_of.values()):
        named = [iso3 for iso3 in own if oecd_region_of[iso3] == region]
        remainders[region] = remainder_path(wide.loc[region], wide.loc[named].sum())
    paths = {iso3: wide.loc[iso3] if iso3 in own else remainders[region] for iso3, region in oecd_region_of.items()}
    return pd.DataFrame(paths).T, own


def oecd_gdp_forward(
    oecd: pd.DataFrame,
    oecd_region_of: Mapping[str, str],
    levels_2025: pd.Series,
    years: tuple[int, ...] = FORWARD_YEARS,
) -> pd.DataFrame:
    """GDP after 2025 from the OECD's path, rebased to the World Bank's 2025 level.

    Returns:
        Rows of ``iso3``, ``year``, ``value``, ``status`` and ``source``.
    """
    paths, own = oecd_country_paths(oecd, oecd_region_of)
    gdp = rebase(levels_2025, paths)
    named = gdp.loc[gdp.index.isin(own)]
    rest = gdp.loc[~gdp.index.isin(own)]
    source = f"OECD EO117 {OECD_SCENARIO} {OECD_MEASURE}"
    return pd.concat(
        [
            wide_to_rows(named, years, "ready", dict.fromkeys(named.index, source)),
            wide_to_rows(
                rest,
                years,
                "provisional",
                {iso3: f"{source}, {oecd_region_of[iso3]} less named" for iso3 in rest.index},
            ),
        ],
        ignore_index=True,
    )


# --- Loading, for the walk -----------------------------------------------------------------


def replace_forward_gdp(committed: pd.DataFrame, fetched: pd.DataFrame, last_year: int = LAST_YEAR) -> pd.DataFrame:
    """Swap the committed table's GDP rows after ``last_year`` for the fetched table's."""
    forward_gdp = (committed["variable"] == "GDP") & (committed["year"] > last_year)
    return pd.concat([committed[~forward_gdp], fetched], ignore_index=True)


def regional_economy(countries: pd.DataFrame, country_regions: Mapping[str, str]) -> pd.DataFrame:
    """Sum a country ledger into game regions: rows of ``region``, ``year``, ``variable``, ``value``.

    A country with no row for a year adds nothing to that year, so a region's growth
    ratio is only like-for-like where its countries report at both ends (Taiwan has no
    rows at all).
    """
    mapped = countries[countries["country"].isin(list(country_regions))]
    region = mapped["country"].map(country_regions).rename("region")
    totals = mapped.groupby([region, mapped["year"], mapped["variable"]])["value"].sum()
    return totals.astype(float).reset_index()


def gdp_source(force_fallback: bool = False, fetched: Path = OECD_GDP_TABLE) -> str:
    """Name the GDP path ``load_economy`` uses with the same arguments."""
    return GDP_SOURCE_FETCHED if fetched.exists() and not force_fallback else GDP_SOURCE_FALLBACK


def load_economy(
    force_fallback: bool = False,
    committed: Path = ECONOMY_TABLE,
    fetched: Path = OECD_GDP_TABLE,
    country_regions: Mapping[str, str] | None = None,
) -> pd.DataFrame:
    """Load GDP and population by game region and year, as the economy-size step reads them.

    The committed table supplies the record and population; GDP after 2025 comes from the
    fetched OECD table where it exists, and from the committed fallback otherwise (or when
    ``force_fallback``). ``gdp_source`` names which.
    """
    countries = pd.read_csv(committed, comment="#")
    if gdp_source(force_fallback, fetched) == GDP_SOURCE_FETCHED:
        countries = replace_forward_gdp(countries, pd.read_csv(fetched, comment="#"))
    return regional_economy(countries, country_regions or load_country_regions())


def block_shares(countries: pd.DataFrame, members: pd.DataFrame, country_regions: Mapping[str, str]) -> BlockShares:
    """Return each EXIOBASE block's split between game regions, by its members' 2011 GDP.

    2011 because the table being split is 2011's. After it each region grows with its own
    countries. A member with no GDP figure (North Korea) has no weight.

    Args:
        countries: The country ledger, as committed in ``data/baseline/economy.csv``.
        members: The country concordance: ``iso3`` and ``exiobase_region``.
        country_regions: {ISO3: game region}.

    Returns:
        {block: {game region: share}} for the blocks whose members sit in several regions.
    """
    gdp = countries[(countries["variable"] == "GDP") & (countries["year"] == FIRST_YEAR)].set_index("country")["value"]
    weighted = members.assign(region=members["iso3"].map(country_regions), gdp=members["iso3"].map(gdp).fillna(0.0))
    shares = {}
    for block, rows in weighted.groupby("exiobase_region"):
        if rows["region"].nunique() > 1:
            by_region = rows.groupby("region")["gdp"].sum()
            shares[str(block)] = (by_region / by_region.sum()).to_dict()
    return shares


def load_block_shares() -> BlockShares:
    """Return :func:`block_shares` from the committed tables."""
    members = pd.read_csv(COUNTRY_CONCORDANCE, comment="#")
    return block_shares(pd.read_csv(ECONOMY_TABLE, comment="#"), members, load_country_regions())


def growth_factors(
    ledger: pd.DataFrame, year: int, base_year: int = FIRST_YEAR, variable: str = "GDP"
) -> dict[str, float]:
    """Return {region: value in ``year`` over value in ``base_year``} for one ledger variable."""
    rows = ledger[ledger["variable"] == variable].pivot(index="region", columns="year", values="value")
    if year not in rows.columns or base_year not in rows.columns:
        raise ValueError(f"the ledger has no {variable} for {base_year} and {year}")
    return (rows[year] / rows[base_year]).to_dict()


ECONOMY_HEADER = """\
Real GDP and population by country (ISO3) and year: the inputs to the economy-size step of
the baseline walk, summed to game regions on load (redworlds.jobs.prepare_economy.load_economy).
2011-2025, yearly: World Bank World Development Indicators (https://data.worldbank.org),
CC BY 4.0. status is provisional where a country's figure is carried forward from an
earlier year. Taiwan has no World Bank series and has no rows.
2030-2100, five-yearly, each the World Bank's 2025 level grown along a published path:
population from KC, S. (2026), SSP Population and Human-Capital Projections, 2025-Rebased
(zen2025V01), SSP2, https://doi.org/10.5281/zenodo.21738149, CC BY 4.0 (a territory with
no KC row takes its game region's growth: provisional). GDP to 2050 from the regional
growth rates of IEA (2026), World Energy Outlook 2026, Table 2.1, p. 115, CC BY 4.0
(data/baseline/gdp_growth_outlook.csv; provisional); after 2050, GDP per head growing 1.6%
a year on KC's population (placeholder). This GDP is the fallback: where the OECD's
long-term scenarios have been fetched, data/oecd/economy_gdp.csv replaces it on load.
tier: committed (from open data), read off (from a cited report's printed figures).
Do not edit by hand; re-run the job."""

OECD_HEADER = """\
Real GDP by country after 2025 from the OECD's long-term scenarios (Economic Outlook 117,
dataflow DSD_EO_LTB@DF_EO_LTB), case BAU1, measure GDPVTRD: each country's growth from 2025
applied to its World Bank 2025 level. A country the OECD file does not name takes its OECD
region's growth less the countries named there (provisional).
Built locally by redworlds.jobs.prepare_economy from a fetched file. Not to be committed."""


# --- The job --------------------------------------------------------------------------------


def load_kc_population(path: Path = KC_RAW) -> pd.DataFrame:
    """Read KC's SSP2 file and sum it to people by country and year."""
    columns = ["region", "region_level", "Time", "agest", "pop"]
    return kc_country_population(pd.read_csv(path, usecols=columns))


def load_oecd_gdp(path: Path = OECD_RAW) -> pd.DataFrame:
    """Read the OECD long-term scenarios download, keeping the GDP measure and case used here."""
    raw = pd.read_csv(path, usecols=["REF_AREA", "MEASURE", "SCENARIO", "TIME_PERIOD", "OBS_VALUE"])
    return raw[(raw["MEASURE"] == OECD_MEASURE) & (raw["SCENARIO"] == OECD_SCENARIO)]


def load_outlook_regions(path: Path = OUTLOOK_REGIONS) -> pd.DataFrame:
    """Load the country → IEA and OECD outlook region concordance."""
    return pd.read_csv(path, comment="#", keep_default_na=False)


def summary(regional: pd.DataFrame, years: tuple[int, int, int] = (LAST_YEAR, OUTLOOK_LAST_YEAR, 2100)) -> pd.DataFrame:
    """World and regional GDP (trillion) and population (billion), with factors and annual rates."""
    first, middle, last = years
    wide = regional.pivot_table(index="region", columns=["variable", "year"], values="value", aggfunc="sum")
    wide.loc["World"] = wide.sum()
    gdp, people = wide["GDP"], wide["Population"]
    return pd.DataFrame(
        {
            f"gdp_{first}": gdp[first] / 1e12,
            f"gdp_{middle}": gdp[middle] / 1e12,
            f"gdp_{last}": gdp[last] / 1e12,
            f"factor_{first}_{middle}": gdp[middle] / gdp[first],
            f"rate_to_{middle}_%": 100 * ((gdp[middle] / gdp[first]) ** (1 / (middle - first)) - 1),
            f"rate_after_{middle}_%": 100 * ((gdp[last] / gdp[middle]) ** (1 / (last - middle)) - 1),
            f"pop_{first}": people[first] / 1e9,
            f"pop_{middle}": people[middle] / 1e9,
            f"pop_{last}": people[last] / 1e9,
        }
    ).round(3)


def main() -> None:
    """Rebuild ``data/baseline/economy.csv``, and the OECD GDP table where its file is present."""
    country_regions = load_country_regions()
    series = {}
    for variable, (code, _, _) in INDICATORS.items():
        path = WORLD_BANK_RAW / f"{code}.json"
        if not path.exists():
            raise SystemExit(f"World Bank download not found at {path} — see data/README.md")
        series[variable] = country_series(load_indicator(path), country_regions)
    if not KC_RAW.exists():
        raise SystemExit(f"KC SSP2 population file not found at {KC_RAW} — see data/README.md")

    population = population_forward(load_kc_population(), level_in(series["Population"], LAST_YEAR), country_regions)
    population_wide = population.pivot(index="iso3", columns="year", values="value")
    gdp_2025 = level_in(series["GDP"], LAST_YEAR)
    outlook = pd.read_csv(GROWTH_OUTLOOK, comment="#", keep_default_na=False)
    gdp = fallback_gdp_forward(
        outlook,
        load_outlook_regions(),
        level_in(series["GDP"], OUTLOOK_BASE_YEAR),
        gdp_2025,
        population_wide,
    )
    ledger = pd.concat(
        [
            observed_rows(series["GDP"], "GDP"),
            observed_rows(series["Population"], "Population"),
            ledger_rows(population, "Population", tier="committed"),
            ledger_rows(gdp, "GDP", tier="read off"),
        ],
        ignore_index=True,
    ).sort_values(["country", "variable", "year"], ignore_index=True)
    write_with_header(ledger, ECONOMY_TABLE, ECONOMY_HEADER)
    print(f"Wrote {ECONOMY_TABLE} ({len(ledger)} rows)")

    oecd_world_factor = None
    if OECD_RAW.exists():
        regions = load_outlook_regions()
        oecd_raw = load_oecd_gdp()
        oecd = oecd_gdp_forward(oecd_raw, dict(zip(regions["iso3"], regions["oecd_region"], strict=True)), gdp_2025)
        world = oecd_raw[oecd_raw["REF_AREA"] == "W"].set_index("TIME_PERIOD")["OBS_VALUE"]
        oecd_world_factor = (world[OUTLOOK_LAST_YEAR] / world[LAST_YEAR], world[2100] / world[LAST_YEAR])
        write_with_header(ledger_rows(oecd, "GDP", tier="fetched", licence=OECD_LICENCE), OECD_GDP_TABLE, OECD_HEADER)
        print(f"Wrote {OECD_GDP_TABLE} (gitignored; not to be committed)")
    else:
        print(f"No OECD file at {OECD_RAW}: the walk uses the committed fallback for GDP after 2025.")

    for force_fallback in (False, True) if OECD_GDP_TABLE.exists() else (True,):
        print(f"\nGDP path: {gdp_source(force_fallback)}. GDP in trillion constant 2015 US$, population in billion.")
        print(summary(load_economy(force_fallback, country_regions=country_regions)).to_string())
    print_published_world(outlook, oecd_world_factor)


def print_published_world(outlook: pd.DataFrame, oecd_world_factor: tuple[float, float] | None) -> None:
    """Print the published world figures the inputs come from, for reading the tables above.

    These are weighted at purchasing power parity, so a world factor is higher than the sum
    above (at market exchange rates), where slower-growing rich countries weigh more. CMIP7
    Medium's figures are in ``data/baseline/comparison.csv`` and printed by the scoreboard.
    """
    iea = compound_path(outlook[outlook["outlook_row"] == "World"], [OUTLOOK_BASE_YEAR, LAST_YEAR, OUTLOOK_LAST_YEAR])
    print("\nPublished world figures (GDP at PPP), for comparison:")
    print(f"  IEA WEO 2026, Table 2.1 world rates: GDP factor 2025-2050 {iea[2050] / iea[LAST_YEAR]:.3f}")
    print("  IEA WEO 2026, Table B.1 (p. 490): population 9.618 billion in 2050")
    print("  KC 2026 SSP2 as published (before rebasing): 9.59 billion in 2050, 9.89 in 2100")
    if oecd_world_factor is not None:
        to_2050, to_2100 = oecd_world_factor
        print(f"  OECD EO117 BAU1, world: GDP factor 2025-2050 {to_2050:.3f}, 2025-2100 {to_2100:.3f}")


if __name__ == "__main__":
    main()
