"""Fit the materials step: one stock curve for every country, and a build speed for each region.

The rule is in ``engine/materials.py``. This job sets its numbers and writes them to
``data/baseline/materials.csv``.

**The curve** (stock wanted against income) is one for the world. Cement's is the best of a
grid of curves, each scored on how well it reproduces cement made per head in
``COUNTRIES`` over 1960-2019 when each country is given one build speed of its own. Steel's
early record is an estimate, so its ceiling and lifetime are published figures instead
(Pauliuk, Wang and Müller 2013: 13 tonnes a head) and its climb with income is cement's.

**The build speed** of each game region is the one that best reproduces its own tonnes over
2011-2023, from the stock standing in 2011. Two patterns are fitted beside them, as the ends
of the dial: the median speed of the Latin American countries in the sample and of the East
Asian ones, over 1960-2019.

**The gap.** Where a region makes more or less than the rule in the last recorded year, the
gap closes at the rate such gaps have closed in the country histories: the median country's
share left after ten years.

The job prints two tests it does not fit to: the years 2001-2019 predicted by speeds fitted
on 1960-2000, beside a guess of no change; and cement in 2024 by region.

Run with ``just fit-materials``. Needs the raw downloads of ``jobs/prepare_materials.py`` and
the cached 2011 world.

References:
  - docs/design/technology_change.md — "Testing it: cement per person against income"
"""

from collections.abc import Sequence
from itertools import product
from pathlib import Path
from typing import NamedTuple

import numpy as np
import pandas as pd
import pymrio

from redworlds.config import load_config
from redworlds.engine.io_tables import CO2_STRESSOR, GHG_EXTENSION
from redworlds.engine.materials import StockCurve, wanted_stock
from redworlds.jobs.build_baseline import WALK_BASE_NAME
from redworlds.jobs.materials import (
    BASE_YEAR,
    EAST_ASIAN,
    LATIN_AMERICAN,
    MATERIALS,
    MATERIALS_LEDGER,
    PRODUCTS,
    RECORD_LAST_YEAR,
    material_tonnes,
    region_drivers,
)
from redworlds.jobs.prepare_economy import load_economy
from redworlds.jobs.prepare_electricity import write_with_header
from redworlds.jobs.prepare_materials import (
    CEMENT,
    CEMENT_PROCESS_CO2,
    INCOME,
    POPULATION,
    STEEL,
    load_country_histories,
    load_material_history,
)

LATIN_AMERICA: tuple[str, ...] = ("BRA", "MEX", "COL", "ARG", "CHL", "PER")
EAST_ASIA: tuple[str, ...] = ("JPN", "KOR", "TWN", "CHN", "VNM")
BUILT: tuple[str, ...] = ("USA", "GBR", "FRA", "DEU", "ITA", "ESP", "CAN", "AUS", "SWE")
OTHERS: tuple[str, ...] = ("TUR", "EGY", "IDN", "THA", "MYS", "IND", "PAK", "ZAF", "MAR")
COUNTRIES: tuple[str, ...] = (*BUILT, *EAST_ASIA, *LATIN_AMERICA, *OTHERS)
FIT_YEARS: tuple[int, int] = (1960, 2019)
EARLY_YEARS: tuple[int, int] = (1960, 2000)
LATE_YEARS: tuple[int, int] = (2001, 2019)
GAP_YEARS: int = 10
SPEEDS: np.ndarray = np.geomspace(0.002, 0.5, 120)

# The curves tried for cement. Lifetimes are those the stock literature uses (60-80 years, R10) and one below.
CURVE_GRID: dict[str, tuple[float, ...]] = {
    "ceiling": (20.0, 25.0, 30.0, 35.0, 40.0),
    "half_income": (4500.0, 6000.0, 8000.0, 10000.0),
    "steepness": (1.5, 2.5, 4.0),
    "lifetime": (50.0, 60.0, 70.0, 80.0),
}
STEEL_CEILING: float = 13.0
STEEL_LIFETIME: float = 40.0
MIN_MAKER_KG: float = 20.0  # a country making less steel a head than this in 2011 is left out of the medians

LICENCE: str = "CC BY 4.0"
HEADER: str = """\
The materials step of the baseline walk: how steel and cement made in each game region follow
income after 2023. Stock wanted per head = ceiling / (1 + (half_income / income) ** steepness);
made in a year = stock / lifetime + build_speed x (stock wanted - stock), plus what is left of
the gap between the record and that rule in 2023 (redworlds.engine.materials).
build_speed by region is fitted on the region's tonnes 2011-2023. The World rows named
latin_american and east_asian are the two ends of the dial: the median speed of six and five
countries' own histories, 1960-2019. income is GDP per head in 2011 international dollars.
Sources: see data/baseline/material_history.csv, whose figures these are fitted on.
Written by redworlds.jobs.fit_materials. Do not edit by hand; re-run the job."""


class History(NamedTuple):
    """One country's or region's yearly record as arrays: tonnes (Mt), people (millions), income per head."""

    years: np.ndarray
    made: np.ndarray
    people: np.ndarray
    income: np.ndarray


class Fit(NamedTuple):
    """The best build speed and its error: root-mean-square, over the mean of the record, per head."""

    speed: float
    error: float


def country_history(countries: dict[str, pd.DataFrame], material: str, iso3: str) -> History:
    """Return one country's record; income before its first and after its last figure is held."""
    made = countries[material][iso3].dropna()
    people = countries[POPULATION][iso3].reindex(made.index).interpolate(limit_direction="both")
    income = (countries[INCOME][iso3] / countries[POPULATION][iso3]).reindex(made.index)
    income = income.interpolate(limit_direction="both")
    return History(made.index.to_numpy(), made.to_numpy(), people.to_numpy(), income.to_numpy())


def region_history(history: pd.DataFrame, economy: pd.DataFrame, region: str, material: str) -> History:
    """Return one region's record; income is only read from 2011 on, where it is the walk's own."""
    rows = history[history["region"] == region].set_index("year").loc[:RECORD_LAST_YEAR]
    income = region_drivers(history, economy, region)[INCOME]
    filled = rows[INCOME].bfill().where(rows.index < BASE_YEAR, income.reindex(rows.index))
    return History(
        rows.index.to_numpy(), rows[material].to_numpy(), rows[POPULATION].to_numpy(), filled.to_numpy(dtype=float)
    )


def stock_before(record: History, first_year: int, lifetime: float) -> float:
    """Return the stock standing at the start of ``first_year`` from what was made before it."""
    stock = 0.0
    for made in record.made[record.years < first_year]:
        stock = stock * (1.0 - 1.0 / lifetime) + made
    return stock


def rule_per_head(record: History, curve: StockCurve, speeds: np.ndarray, span: tuple[int, int]) -> np.ndarray:
    """Return what the rule makes per head over ``span``, a row per year and a column per speed.

    The stock at the start is the record's; after that the rule runs on what it made itself.
    """
    inside = (record.years >= span[0]) & (record.years <= span[1])
    stock = np.full(len(speeds), stock_before(record, span[0], curve.lifetime))
    rows = []
    for people, income in zip(record.people[inside], record.income[inside], strict=True):
        made = np.maximum(stock / curve.lifetime + speeds * (wanted_stock(income, curve) * people - stock), 0.0)
        rows.append(made / people)
        stock = stock * (1.0 - 1.0 / curve.lifetime) + made
    return np.array(rows)


def errors(record: History, modelled: np.ndarray, years: np.ndarray, span: tuple[int, int]) -> np.ndarray:
    """Return each column's root-mean-square error over ``span``, as a share of the record's mean."""
    inside = (record.years >= span[0]) & (record.years <= span[1])
    observed = (record.made / record.people)[inside]
    rows = modelled[(years >= span[0]) & (years <= span[1])]
    return np.sqrt(((rows - observed[:, None]) ** 2).mean(axis=0)) / observed.mean()


def fit_speed(record: History, curve: StockCurve, span: tuple[int, int]) -> Fit:
    """Return the build speed that best reproduces the record over ``span``."""
    years = np.arange(span[0], span[1] + 1)
    error = errors(record, rule_per_head(record, curve, SPEEDS, span), years, span)
    best = int(error.argmin())
    return Fit(float(SPEEDS[best]), float(error[best]))


def fit_curve(records: Sequence[History], span: tuple[int, int] = FIT_YEARS) -> list[tuple[float, StockCurve]]:
    """Return every curve of the grid with its mean error over the countries, best first."""
    curves = [StockCurve(*values) for values in product(*CURVE_GRID.values())]
    scored = [(float(np.mean([fit_speed(r, curve, span).error for r in records])), curve) for curve in curves]
    return sorted(scored, key=lambda pair: pair[0])


def gap_left(record: History, curve: StockCurve, speed: float, span: tuple[int, int] = FIT_YEARS) -> float:
    """Return the share of the gap between the record and the rule still there ``GAP_YEARS`` later.

    Here the rule runs on the stock the record built, so each year's gap is its own.
    """
    gaps = []
    for year, made, people, income in zip(*record, strict=True):
        if span[0] <= year <= span[1]:
            stock = stock_before(record, year, curve.lifetime)
            rule = max(stock / curve.lifetime + speed * (wanted_stock(income, curve) * people - stock), 0.0)
            gaps.append((made - rule) / people)
    first, later = np.array(gaps[:-GAP_YEARS]), np.array(gaps[GAP_YEARS:])
    return float(first @ later / (first @ first))


def yearly_fade(left: float) -> float:
    """Return the share of a gap that closes each year, from the share left after ``GAP_YEARS``."""
    return 1.0 - max(left, 0.0) ** (1.0 / GAP_YEARS)


def cement_process_share(base: pymrio.IOSystem, history: pd.DataFrame) -> float:
    """Return the share of the world cement product's CO2 in the base year that is chemistry.

    One share for the world: by region the table and the record disagree on the level by up to
    a factor of two, so a regional share would mostly measure that.
    """
    table = getattr(base, GHG_EXTENSION).F.loc[CO2_STRESSOR]
    cement_mt = float(table[table.index.get_level_values(1) == PRODUCTS[CEMENT]].sum()) * 1e-3
    return float(history.loc[history["year"] == BASE_YEAR, CEMENT_PROCESS_CO2].sum()) / cement_mt


def ledger_row(variable: str, value: float, unit: str, source: str, region: str = "World", **labels: str) -> dict:
    """One row of the step's table."""
    row = {
        "step": MATERIALS,
        "region": region,
        "year": RECORD_LAST_YEAR + 1,
        "variable": variable,
        "value": float(f"{value:.4g}"),
        "unit": unit,
        "status": "provisional",
        "kind": "background",
        "tier": "committed",
        "source": source,
        "licence": LICENCE,
    }
    return row | labels


def curve_rows(material: str, curve: StockCurve, source: str) -> list[dict]:
    """The four rows of a material's stock curve."""
    return [
        ledger_row(f"{material}_stock_ceiling", curve.ceiling, "tonnes a head", source),
        ledger_row(f"{material}_half_income", curve.half_income, "2011 international dollars a head", source),
        ledger_row(f"{material}_steepness", curve.steepness, "exponent", source),
        ledger_row(f"{material}_lifetime", curve.lifetime, "years", source),
    ]


def speed_rows(material: str, regions: dict[str, Fit], patterns: dict[str, float], fade: float) -> list[dict]:
    """A material's build speeds, by region and for the two patterns, and how fast the gap closes."""
    unit = "share of the gap to the wanted stock closed a year"
    dial = {"kind": "named assumption"}
    rows = [
        ledger_row(
            f"{material}_build_speed",
            fit.speed,
            unit,
            f"Fitted on the region's tonnes 2011-2023 (error {fit.error:.0%} of the mean)",
            region,
            **dial,
        )
        for region, fit in regions.items()
    ]
    names = {LATIN_AMERICAN: LATIN_AMERICA, EAST_ASIAN: EAST_ASIA}
    rows += [
        ledger_row(
            f"{material}_build_speed_{pattern}",
            speed,
            unit,
            f"Median of {', '.join(names[pattern])}, 1960-2019: one end of the dial",
            **dial,
        )
        for pattern, speed in patterns.items()
    ]
    note = "Median country: share of a gap to the rule left after ten years, 1960-2019"
    return [*rows, ledger_row(f"{material}_gap_fade", fade, "share of the gap closed a year", note)]


def fit_material(material: str, curve: StockCurve, history: pd.DataFrame, economy: pd.DataFrame) -> list[dict]:
    """Fit one material's speeds and gap, print them, and return their rows."""
    countries = load_country_histories()
    records = {
        iso3: country_history(countries, material, iso3)
        for iso3 in COUNTRIES
        if iso3 in countries[material]
        and countries[material][iso3][BASE_YEAR] / countries[POPULATION][iso3][BASE_YEAR] * 1e3 >= MIN_MAKER_KG
    }
    fits = {iso3: fit_speed(record, curve, FIT_YEARS) for iso3, record in records.items()}
    print(f"\n{material}: build speed by country, {FIT_YEARS[0]}-{FIT_YEARS[1]} (mean error over the mean)")
    print("  " + ", ".join(f"{iso3} {fit.speed:.3f} ({fit.error:.0%})" for iso3, fit in fits.items()))
    patterns = {
        pattern: float(np.median([fits[iso3].speed for iso3 in members if iso3 in fits]))
        for pattern, members in ((LATIN_AMERICAN, LATIN_AMERICA), (EAST_ASIAN, EAST_ASIA))
    }
    left = float(np.median([gap_left(records[iso3], curve, fits[iso3].speed) for iso3 in records]))
    regions = {
        region: fit_speed(region_history(history, economy, region, material), curve, (BASE_YEAR, RECORD_LAST_YEAR))
        for region in sorted(history["region"].unique())
    }
    print(f"  patterns: {patterns}; share of a gap left after {GAP_YEARS} years: {left:.2f}")
    print("  " + "; ".join(f"{region} {fit.speed:.3f} ({fit.error:.0%})" for region, fit in regions.items()))
    print_held_out(records, curve)
    return speed_rows(material, regions, patterns, yearly_fade(left))


def print_held_out(records: dict[str, History], curve: StockCurve) -> None:
    """Print the test on 2001-2019, with speeds fitted on 1960-2000, beside a guess of no change since 2000."""
    rule, no_change = [], []
    for record in records.values():
        speed = fit_speed(record, curve, EARLY_YEARS).speed
        years = np.arange(EARLY_YEARS[0], LATE_YEARS[1] + 1)
        path = rule_per_head(record, curve, np.array([speed]), (EARLY_YEARS[0], LATE_YEARS[1]))
        rule.append(errors(record, path, years, LATE_YEARS)[0])
        last = (record.made / record.people)[record.years == EARLY_YEARS[1]][0]
        no_change.append(errors(record, np.full((len(years), 1), last), years, LATE_YEARS)[0])
    print(f"  held out {LATE_YEARS[0]}-{LATE_YEARS[1]}: rule {np.mean(rule):.2f}, no change {np.mean(no_change):.2f}")


def main() -> None:
    """Fit both materials, write the parameters, and print the fit, the tests and the path to 2100."""
    history = load_material_history()
    economy = load_economy()
    countries = load_country_histories()
    scored = fit_curve([country_history(countries, CEMENT, iso3) for iso3 in COUNTRIES])
    print("Cement curves, best first (mean error; ceiling, half income, steepness, lifetime):")
    for error, curve in scored[:5]:
        print(f"  {error:.4f}  {curve}")
    cement = scored[0][1]
    steel = StockCurve(STEEL_CEILING, cement.half_income, cement.steepness, STEEL_LIFETIME)
    share = cement_process_share(pymrio.load_all(Path(load_config()["data"]["worlds_path"]) / WALK_BASE_NAME), history)
    rows = [
        *curve_rows(CEMENT, cement, f"Best of a grid on {len(COUNTRIES)} countries' cement per head, 1960-2019"),
        *fit_material(CEMENT, cement, history, economy),
        *curve_rows(
            STEEL,
            steel,
            "Ceiling: Pauliuk, Wang and Müller 2013 (13 +/- 2 t a head); lifetime 40 years, the low end of the "
            "stock literature's range (R10); climb with income: cement's",
        ),
        *fit_material(STEEL, steel, history, economy),
        ledger_row(
            "cement_process_share",
            share,
            "share of the cement product's CO2 in 2011",
            "Andrew's world process CO2 in 2011 over the table's CO2 for the cement product",
        ),
    ]
    parameters = pd.DataFrame(rows)
    write_with_header(parameters, MATERIALS_LEDGER, HEADER)
    print(f"\nWrote {MATERIALS_LEDGER} ({len(parameters)} rows)")

    tonnes = material_tonnes(history, parameters, economy)
    pd.set_option("display.width", 220)
    record = history[history["year"] == RECORD_LAST_YEAR + 1].set_index("region")[CEMENT]
    test = pd.DataFrame({"rule": tonnes.xs(CEMENT, level="material")[RECORD_LAST_YEAR + 1], "record": record})
    test.loc["World"] = test.sum()
    print(f"\nCement in {RECORD_LAST_YEAR + 1}, Mt, not fitted to:\n{test.round(0).to_string()}")
    for material in (CEMENT, STEEL):
        table = tonnes.xs(material, level="material")[[BASE_YEAR, 2023, 2025, 2030, 2040, 2050, 2075, 2100]]
        table.loc["World"] = table.sum()
        print(f"\n{material}, Mt:\n{table.round(0).to_string()}")


if __name__ == "__main__":
    main()
