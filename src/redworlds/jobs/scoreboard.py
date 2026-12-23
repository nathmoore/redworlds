"""The scoreboard: the walk's CO2 path, printed beside the published figures it is checked against.

One short report in a fixed form, so that two rounds of work can be set side by side. Seven
sections: 1 the past, 2 the path, 3 the regions, 4 each step's weight, 5 how much is still
crude, 6 what changed (a pointer: the session that runs the scoreboard writes it in the plan),
7 the physical check, electricity, steel and cement per person.

Reads:

- ``<worlds_path>/walk_co2.csv``, written by the walk job: columns ``run, year, region,
  co2_gt``. ``run`` is ``walk`` for the full walk on the default economy inputs,
  ``walk_fallback_gdp`` for the same walk on the committed fallback GDP, and
  ``growth_only`` for growth alone with electricity held at 2025 (the curve each later
  step is measured against); ``region`` is a game region or ``World``. Years are the
  snapshot years (2011, 2015, 2019, 2025, then every five years to 2100). Beside it,
  ``walk_co2.json`` gives each run's stamp, steps and GDP source. The ``without_<step>``
  runs (the full walk with one step left out, at 2025, 2050 and 2100) give section 4.
- ``<worlds_path>/walk_sectors.csv`` (``run, year, region, sector, co2_gt``: the walk's CO2 by
  region and comparison group in 2011 and 2023) and ``data/baseline/sector_co2.csv`` (the
  record), for section 1.
- ``<worlds_path>/walk_electricity.csv`` (``run, year, region, twh``: generation, observed to
  2025 and the need the walk works out after), for section 7.
- ``data/research/medium_regions.csv``, optional and local only: CMIP7 Medium's CO2 by game
  region (columns ``region, year, co2_gt, line_up, r10_pieces``; ``#`` lines are comments).
  Its regional figures are not committed (plan 03, Q21); without the file section 3 says so.
- ``data/baseline/comparison.csv``, hand-entered: CMIP7 Medium, the IEA's Current Policies
  Scenario and the post-2050 band. It is a comparison and never an input to the walk.
- The economy table, through ``load_economy``, for the walk's world GDP and population.

The walk's GDP is a sum of countries at market exchange rates (constant 2015 US$); the
published figures are at purchasing power parity. The units differ, so GDP is compared by
its growth, not its level.

The pass marks in section 1 are a proposal (plan 03, R18), not decided (Q2).

Boundaries differ and are not adjusted. The walk and CMIP7 Medium are fossil and industrial
CO2. The IEA's figure is energy-related CO2. Each row of the report says which it is.

Warming is on a CO2-only basis: the temperature in 2023 plus a fixed amount per 1,000 Gt of
cumulative CO2 from 2024 (IPCC AR6 WG1, the transient climate response to cumulative
emissions). Methane and nitrous oxide are not in it.

Run with ``just scoreboard``. Needs ``config/config.toml`` and the walk's curve file.

References:
  - docs/plans/03-baseline-walk.md — the scoreboard and task 3
  - docs/design/baseline_walk.md — Tracking against CMIP7 Medium
"""

import json
from collections.abc import Collection
from pathlib import Path

import numpy as np
import pandas as pd

from redworlds.config import load_config
from redworlds.jobs.capture_removal import after_capture_and_removal, taken_out
from redworlds.jobs.hindcast_sectors import CHECK_YEAR, observed_co2_by_group
from redworlds.jobs.materials import CEMENT, STEEL, load_materials_inputs
from redworlds.jobs.prepare_economy import GDP_SOURCE_FALLBACK, load_economy
from redworlds.jobs.prepare_electricity import BASELINE_DATA, REPO_ROOT
from redworlds.jobs.prepare_sector_co2 import load_sector_co2
from redworlds.jobs.sector_groups import CRUDE_INTENSITY, FUEL_SUPPLY, INDUSTRY
from redworlds.jobs.walk_baseline import ELECTRICITY_MIX, STEPS

COMPARISON_CSV = BASELINE_DATA / "comparison.csv"
CURVE_FILE = "walk_co2.csv"
RECORD_FILE = "walk_co2.json"
SECTORS_FILE = "walk_sectors.csv"
ELECTRICITY_FILE = "walk_electricity.csv"
MEDIUM_REGIONS_CSV = REPO_ROOT / "data" / "research" / "medium_regions.csv"
MEDIUM_REGION_COLUMNS = ("region", "year", "co2_gt", "line_up", "r10_pieces")
CURVE_COLUMNS = ("run", "year", "region", "co2_gt")
COMPARISON_COLUMNS = ("scenario", "variable", "region", "year", "value", "unit", "series", "source", "licence", "note")

WALK_RUN = "walk"
FALLBACK_RUN = "walk_fallback_gdp"
GROWTH_RUN = "growth_only"
# {run: how its one line in section 2 names it}
OTHER_RUNS: dict[str, str] = {
    FALLBACK_RUN: "committed fallback GDP",
    GROWTH_RUN: "growth alone, electricity held at 2025, no intensity step",
}
WORLD = "World"
MEDIUM = "CMIP7 Medium"
IEA_CPS = "IEA CPS 2026"
BAND = "Frozen-policy band"

FIRST_CUMULATIVE_YEAR = 2024
LAST_YEAR = 2100

# Warming on a CO2-only basis. 1.27 C in 2023 is the marker workbook's median (MAGICC);
# 0.45 C per 1,000 Gt is IPCC AR6 WG1 (SPM D.1.1), likely range 0.27 to 0.63.
TEMPERATURE_2023_C = 1.27
WARMING_PER_1000_GT = 0.45
WARMING_PER_1000_GT_LOW = 0.27
WARMING_PER_1000_GT_HIGH = 0.63

# Pass marks for section 1: how far the walk may sit from the record, in per cent, in the last
# year of the record. A proposal (plan 03, R18), not decided (plan 03, Q2).
WORLD_MARK_PCT = 10.0
WORLD_LOOK_AGAIN_PCT = 15.0  # between the mark and this: look again; over it: fail
GROUP_MARK_PCT = 15.0
GROUP_MARKS_PCT: dict[str, float] = {INDUSTRY: 20.0, FUEL_SUPPLY: 30.0}
REGION_MARK_PCT = 25.0
LARGE_REGION_SHARE = 0.10  # a large region holds at least this share of the record's world total
PASS, LOOK_AGAIN, FAIL, REPORTED = "pass", "look again", "fail", "reported"

# Steps whose forward rows are all marked ``placeholder``: every row of
# data/baseline/intensity_rates.csv.
PLACEHOLDER_STEPS: tuple[str, ...] = (CRUDE_INTENSITY,)
MIX_LABEL = "named assumption (the solar and wind ceiling), with fossil plants filling what clean supply leaves"
WEIGHT_YEARS = (2050, 2100)
REGION_YEARS = (2025, 2050, 2100)
PER_PERSON_YEARS = (2011, 2025, 2050, 2100)
DAYS_PER_YEAR = 365
MACKAY_BRITAIN_KWH = 18  # Britain's electricity, Sustainable Energy - Without the Hot Air
MACKAY_ELECTRIFIED_KWH = 48  # his plans for an electrified Britain
RUN_HINT = "Run the walk job (just walk-baseline)."

FOSSIL_BOUNDARY = "fossil and industrial CO2"
ENERGY_BOUNDARY = "energy-related CO2 (a different boundary, not adjusted)"


def load_comparison(path: Path = COMPARISON_CSV) -> pd.DataFrame:
    """Read the hand-entered comparison table; lines starting with ``#`` are comments."""
    return pd.read_csv(path, comment="#")


def load_walk_curve(worlds_path: Path | None = None) -> pd.DataFrame:
    """Read the walk's CO2 curve, with a plain message if the walk has not written it yet."""
    folder = worlds_path or Path(load_config()["data"]["worlds_path"])
    path = folder / CURVE_FILE
    if not path.exists():
        raise SystemExit(f"The walk's CO2 curve is not at {path}. Run the walk job first (just walk-baseline).")
    curve = pd.read_csv(path)
    missing = [column for column in CURVE_COLUMNS if column not in curve.columns]
    if missing:
        raise SystemExit(f"{path} is missing the columns {missing}; expected {list(CURVE_COLUMNS)}.")
    return curve


def load_walk_record(worlds_path: Path | None = None) -> dict:
    """Read the walk's record of its runs: each run's stamp and GDP source."""
    folder = worlds_path or Path(load_config()["data"]["worlds_path"])
    return json.loads((folder / RECORD_FILE).read_text())


def world_totals(economy: pd.DataFrame, variable: str) -> pd.Series:
    """{year: world total} of one economy variable, summed over the game regions."""
    return economy[economy["variable"] == variable].groupby("year")["value"].sum()


def annual_rate(start: float, end: float, years: float) -> float:
    """Compound annual rate of change, in per cent a year."""
    return ((end / start) ** (1 / years) - 1) * 100


def yearly_curve(curve: pd.DataFrame, run: str = WALK_RUN, region: str = WORLD) -> pd.Series:
    """One run's CO2 for one region, a value for every year, linear between the snapshot years."""
    rows = curve[(curve["run"] == run) & (curve["region"] == region)].sort_values("year")
    if rows.empty:
        raise ValueError(f"No rows for run {run!r}, region {region!r} in the curve")
    years = np.arange(int(rows["year"].min()), int(rows["year"].max()) + 1)
    values = np.interp(years, rows["year"], rows["co2_gt"])
    return pd.Series(values, index=pd.Index(years, name="year"), name="co2_gt")


def cumulative_co2_gt(yearly: pd.Series, first_year: int, last_year: int) -> float:
    """Total CO2 over the years first_year to last_year, both included, each year's figure counted once."""
    if first_year < yearly.index.min() or last_year > yearly.index.max():
        raise ValueError(
            f"The curve runs {yearly.index.min()} to {yearly.index.max()}, not {first_year} to {last_year}"
        )
    return float(yearly.loc[first_year:last_year].sum())


def warming_co2_only(cumulative_gt: float, per_1000_gt: float = WARMING_PER_1000_GT) -> float:
    """Warming in degrees C in the last year, from cumulative CO2 since 2024, on a CO2-only basis."""
    return TEMPERATURE_2023_C + per_1000_gt * cumulative_gt / 1000


def intensity_rate(co2_a: float, co2_b: float, gdp_a: float, gdp_b: float, years: float) -> float:
    """Annual rate of change, in per cent a year, of CO2 per unit of GDP between two dates.

    The caller supplies GDP in any one unit. A fall is negative: -1.6 means 1.6% a year.
    """
    intensity_ratio = (co2_b / gdp_b) / (co2_a / gdp_a)
    return (intensity_ratio ** (1 / years) - 1) * 100


def comparison_value(
    comparison: pd.DataFrame, scenario: str, variable: str, year: int, series: str | None = None
) -> float:
    """One figure from the comparison table, or NaN if the table has no such row."""
    rows = comparison[
        (comparison["scenario"] == scenario) & (comparison["variable"] == variable) & (comparison["year"] == year)
    ]
    if series is not None:
        rows = rows[rows["series"] == series]
    return float(rows["value"].iloc[0]) if len(rows) else float("nan")


def path_table(curve: pd.DataFrame, comparison: pd.DataFrame) -> pd.DataFrame:
    """The walk beside Medium and the IEA: one row per (year, quantity).

    Medium's marker run appears as the harmonised and the native series where both exist,
    with the lowest and highest of the seven models where the table has them. The IEA's
    figure is energy-related CO2 and is shown as printed.
    """
    yearly = yearly_curve(curve)
    medium_co2 = "co2_fossil_industrial"
    rows: list[dict] = []

    def medium(variable: str, year: int, series: str | None = None) -> float:
        return comparison_value(comparison, MEDIUM, variable, year, series)

    for year in (2030, 2050, 2100):
        rows.append(
            {
                "year": year,
                "quantity": f"World {FOSSIL_BOUNDARY}, Gt",
                "walk": float(yearly.loc[year]),
                "medium_harmonised": medium(medium_co2, year, "harmonised"),
                "medium_native": medium(medium_co2, year, "native"),
                "medium_low": medium(f"{medium_co2}_range_low", year),
                "medium_high": medium(f"{medium_co2}_range_high", year),
                "iea_cps": float("nan"),
            }
        )
    rows.append(
        {
            "year": LAST_YEAR,
            "quantity": f"World {FOSSIL_BOUNDARY}, total {FIRST_CUMULATIVE_YEAR}-{LAST_YEAR}, Gt",
            "walk": cumulative_co2_gt(yearly, FIRST_CUMULATIVE_YEAR, LAST_YEAR),
            "medium_harmonised": medium(f"{medium_co2}_cumulative", LAST_YEAR, "harmonised"),
            "medium_native": float("nan"),
            "medium_low": float("nan"),
            "medium_high": float("nan"),
            "iea_cps": float("nan"),
        }
    )
    for year in (2035, 2050):
        rows.append(
            {
                "year": year,
                "quantity": f"IEA Current Policies, {ENERGY_BOUNDARY}; walk is {FOSSIL_BOUNDARY}, Gt",
                "walk": float(yearly.loc[year]),
                "medium_harmonised": float("nan"),
                "medium_native": float("nan"),
                "medium_low": float("nan"),
                "medium_high": float("nan"),
                "iea_cps": comparison_value(comparison, IEA_CPS, "co2_energy_related", year),
            }
        )
    return pd.DataFrame(rows)


def format_number(value: float, decimals: int = 1) -> str:
    """A figure for the report, or a dash where there is none."""
    return "-" if pd.isna(value) else f"{value:,.{decimals}f}"


def format_path_row(row: pd.Series) -> str:
    """One line of section 2 for one row of the path table."""
    parts = [f"walk {format_number(row['walk'])}"]
    if pd.notna(row["medium_harmonised"]) or pd.notna(row["medium_native"]):
        parts.append(
            f"Medium harmonised {format_number(row['medium_harmonised'])}, native {format_number(row['medium_native'])}"
        )
    if pd.notna(row["medium_low"]):
        parts.append(f"seven-model range {format_number(row['medium_low'])} to {format_number(row['medium_high'])}")
    if pd.notna(row["iea_cps"]):
        parts.append(f"IEA CPS about {format_number(row['iea_cps'], 0)}")
    return f"  {row['year']}  {row['quantity']}\n        " + "; ".join(parts)


def warming_lines(curve: pd.DataFrame, comparison: pd.DataFrame) -> list[str]:
    """Warming on a CO2-only basis for the walk and for Medium, with the likely range of the rule."""
    walk_total = cumulative_co2_gt(yearly_curve(curve), FIRST_CUMULATIVE_YEAR, LAST_YEAR)
    medium_total = comparison_value(comparison, MEDIUM, "co2_fossil_industrial_cumulative", LAST_YEAR, "harmonised")
    lines = [
        f"  CO2-only warming in {LAST_YEAR}: {TEMPERATURE_2023_C} C in 2023 plus {WARMING_PER_1000_GT} C per 1,000 Gt"
    ]
    for name, total in (("walk", walk_total), ("Medium", medium_total)):
        low = warming_co2_only(total, WARMING_PER_1000_GT_LOW)
        high = warming_co2_only(total, WARMING_PER_1000_GT_HIGH)
        warming = warming_co2_only(total)
        added = warming - TEMPERATURE_2023_C
        lines.append(f"    {name}: {warming:.2f} C (added {added:.2f} C; likely range {low:.2f} to {high:.2f} C)")
    return lines


def iea_gdp_rate(comparison: pd.DataFrame, period: str) -> float:
    """The IEA's printed world GDP growth (per cent a year, PPP) for a period such as ``2025-35``."""
    rows = comparison[
        (comparison["scenario"] == IEA_CPS)
        & (comparison["variable"] == "gdp_growth_ppp")
        & comparison["unit"].str.contains(period, regex=False)
    ]
    return float(rows["value"].iloc[0]) if len(rows) else float("nan")


def growth_lines(economy: pd.DataFrame, comparison: pd.DataFrame) -> list[str]:
    """The walk's world GDP growth and population beside Medium's and the IEA's."""
    gdp = world_totals(economy, "GDP")
    people = world_totals(economy, "Population") / 1e9
    lines = [
        "  World GDP growth. The walk weighs countries at market exchange rates and the published figures "
        "at purchasing power parity, which by itself makes the walk's world growth lower.",
    ]
    for start, end in ((2030, 2050), (2050, LAST_YEAR)):
        years = end - start
        medium_start = comparison_value(comparison, MEDIUM, "gdp_ppp", start)
        medium_end = comparison_value(comparison, MEDIUM, "gdp_ppp", end)
        walk_text = f"walk x{gdp[end] / gdp[start]:.2f} ({annual_rate(gdp[start], gdp[end], years):.2f}% a year)"
        medium_rate = annual_rate(medium_start, medium_end, years)
        medium_text = f"Medium x{medium_end / medium_start:.2f} ({medium_rate:.2f}% a year)"
        lines.append(f"    {start}-{end}: {walk_text}; {medium_text}")
    for start, end, period in ((2025, 2035, "2025-35"), (2035, 2050, "2035-50")):
        walk = annual_rate(gdp[start], gdp[end], end - start)
        lines.append(
            f"    {start}-{end}: walk {walk:.2f}% a year; IEA CPS {iea_gdp_rate(comparison, period)}% a year ({period})"
        )
    population = []
    for year in (2030, 2035, 2050, LAST_YEAR):
        medium = comparison_value(comparison, MEDIUM, "population", year)
        iea = comparison_value(comparison, IEA_CPS, "population", year) / 1000
        parts = [f"walk {people[year]:.2f}"]
        parts += [f"Medium {medium:.2f}"] if pd.notna(medium) else []
        parts += [f"IEA {iea:.2f}"] if pd.notna(iea) else []
        population.append(f"{year} " + ", ".join(parts))
    lines.append("  World population, billion: " + "; ".join(population))
    return lines


def band_lines(curve: pd.DataFrame, economy: pd.DataFrame, comparison: pd.DataFrame) -> list[str]:
    """The walk's rate of fall in CO2 per unit of GDP after 2050, beside the band."""
    central = comparison_value(comparison, BAND, "co2_per_gdp_rate_central", LAST_YEAR)
    slowest = comparison_value(comparison, BAND, "co2_per_gdp_rate_slowest", LAST_YEAR)
    fastest = comparison_value(comparison, BAND, "co2_per_gdp_rate_fastest", LAST_YEAR)
    co2 = yearly_curve(curve)
    gdp = world_totals(economy, "GDP")
    walk = intensity_rate(co2[2050], co2[LAST_YEAR], gdp[2050], gdp[LAST_YEAR], LAST_YEAR - 2050)
    return [
        f"  CO2 per unit of GDP, 2050 to {LAST_YEAR}: band {fastest}% to {slowest}% a year, central {central}%",
        f"    walk: {walk:.2f}% a year (world CO2 over world GDP at market rates)",
    ]


def run_lines(record: dict) -> list[str]:
    """Each run's stamp and the GDP path it used after 2025."""
    return [
        f"  Run {run}: stamp {about['stamp']}, GDP after 2025 from {about['gdp_source']}"
        for run, about in record["runs"].items()
    ]


def capture_removal_lines(curve: pd.DataFrame) -> list[str]:
    """World CO2 before and after capture and removal, central case, at 2050 and 2100, and over the century."""
    before = yearly_curve(curve).loc[FIRST_CUMULATIVE_YEAR:LAST_YEAR]
    after = after_capture_and_removal(before)
    out = taken_out(before.index).sum()
    return [
        "  Less carbon captured at plants and removed from the air (named assumptions, outside the table):",
        f"    2050 {before[2050]:.1f} Gt before and {after[2050]:.1f} after; 2100 {before[LAST_YEAR]:.1f} and "
        f"{after[LAST_YEAR]:.1f}; total {FIRST_CUMULATIVE_YEAR}-{LAST_YEAR} {before.sum():,.0f} and {after.sum():,.0f} "
        f"({out['capture']:.0f} captured, {out['removal']:.0f} removed)",
    ]


def run_line(curve: pd.DataFrame, run: str) -> str:
    """One other run's world CO2 at 2030, 2050 and 2100, on one line."""
    yearly = yearly_curve(curve, run=run)
    figures = ", ".join(f"{year} {format_number(float(yearly.loc[year]))}" for year in (2030, 2050, LAST_YEAR))
    return f"  Run {run} ({OTHER_RUNS[run]}), world {FOSSIL_BOUNDARY}, Gt: {figures}"


def verdict(difference_pct: float, mark_pct: float, look_again_pct: float | None = None) -> str:
    """Pass within the mark; with a look-again limit, look again up to it; otherwise fail."""
    size = abs(difference_pct)
    if size <= mark_pct:
        return PASS
    if look_again_pct is not None and size <= look_again_pct:
        return LOOK_AGAIN
    return FAIL


def past_table(walk_sectors: pd.DataFrame, record: pd.DataFrame, year: int = CHECK_YEAR) -> pd.DataFrame:
    """The walk's CO2 in the last year of the record beside the record's: the world, each group, each region.

    Args:
        walk_sectors: ``walk_sectors.csv``; only run ``walk`` and ``year`` are read.
        record: The committed sector record (``sector_co2.csv``).
        year: The year to compare.

    Returns:
        One row per line of section 1: ``level`` (world, group or region), ``name``,
        ``walk_gt``, ``record_gt``, ``difference_pct``, ``mark_pct`` and ``verdict``. A region
        holding under ``LARGE_REGION_SHARE`` of the record's world total is ``reported``, with
        no mark. International aviation and shipping count, shared out between regions.
    """
    rows = walk_sectors[(walk_sectors["run"] == WALK_RUN) & (walk_sectors["year"] == year)]
    walk = rows.set_index(["region", "sector"])["co2_gt"]
    observed = observed_co2_by_group(record, (year,))[year].dropna()
    record_world = float(observed.sum())

    def line(level: str, name: str, walk_gt: float, record_gt: float) -> dict:
        difference = (walk_gt / record_gt - 1.0) * 100
        if level == "world":
            mark, result = WORLD_MARK_PCT, verdict(difference, WORLD_MARK_PCT, WORLD_LOOK_AGAIN_PCT)
        elif level == "group":
            mark = GROUP_MARKS_PCT.get(name, GROUP_MARK_PCT)
            result = verdict(difference, mark)
        elif record_gt >= LARGE_REGION_SHARE * record_world:
            mark, result = REGION_MARK_PCT, verdict(difference, REGION_MARK_PCT)
        else:
            mark, result = float("nan"), REPORTED
        return {
            "level": level,
            "name": name,
            "walk_gt": walk_gt,
            "record_gt": record_gt,
            "difference_pct": difference,
            "mark_pct": mark,
            "verdict": result,
        }

    table = [line("world", WORLD, float(walk.sum()), record_world)]
    for sector, record_gt in observed.groupby(level="sector").sum().items():
        table.append(line("group", str(sector), float(walk.xs(sector, level="sector").sum()), float(record_gt)))
    for region, record_gt in observed.groupby(level="region").sum().items():
        table.append(line("region", str(region), float(walk.xs(region, level="region").sum()), float(record_gt)))
    return pd.DataFrame(table)


def format_past_row(row: pd.Series) -> str:
    """One line of section 1."""
    mark = "no mark" if pd.isna(row["mark_pct"]) else f"mark {row['mark_pct']:.0f}%"
    return (
        f"    {row['name']}: walk {format_number(row['walk_gt'], 2)}, record {format_number(row['record_gt'], 2)}, "
        f"{row['difference_pct']:+.1f}% ({mark}): {row['verdict']}"
    )


def past_lines(walk_sectors: pd.DataFrame | None, record: pd.DataFrame, year: int = CHECK_YEAR) -> list[str]:
    """Section 1: the walk in the last year of the record against the record, with the pass marks."""
    lines = [
        f"1. The past ({year}, Gt of CO2, {FOSSIL_BOUNDARY}; walk minus record as a % of the record)",
        "  Pass marks are a proposal (plan 03, R18), not decided (Q2): "
        "world 10% (10 to 15% look again, over 15% fail); "
        "sector groups 15% (industry 20%, fuel supply 30%); large regions 25% (those with at least 10% of the "
        "record's world total; smaller ones are reported, not gated).",
        "  The record gives international flights and ships for the world only; the regions' shares are worked out.",
    ]
    if walk_sectors is None:
        return [*lines[:1], f"  {SECTORS_FILE} is not in the worlds folder. {RUN_HINT}"]
    table = past_table(walk_sectors, record, year)
    for level, title in (("world", "World"), ("group", "Sector groups, world level"), ("region", "Regions")):
        lines.append(f"  {title}")
        lines.extend(format_past_row(row) for _, row in table[table["level"] == level].iterrows())
    return lines


def load_medium_regions(path: Path = MEDIUM_REGIONS_CSV) -> pd.DataFrame | None:
    """Read Medium's regional figures, or None where the local file is absent. ``#`` lines are comments."""
    if not path.exists():
        return None
    table = pd.read_csv(path, comment="#")
    missing = [column for column in MEDIUM_REGION_COLUMNS if column not in table.columns]
    if missing:
        raise SystemExit(f"{path} is missing the columns {missing}; expected {list(MEDIUM_REGION_COLUMNS)}.")
    return table


def regions_lines(
    curve: pd.DataFrame, medium_regions: pd.DataFrame | None, years: Collection[int] = REGION_YEARS
) -> list[str]:
    """Section 3: each region's walk CO2 beside Medium's, with whether the region lines up with Medium's own."""
    lines = ["3. The regions (Gt of CO2; Medium is native fossil and industrial CO2 summed to game regions)"]
    if medium_regions is None:
        lines.append(
            "  Medium's regional figures are not committed (plan 03, Q21); "
            "put them in data/research/medium_regions.csv to see them."
        )
    walk = curve[(curve["run"] == WALK_RUN) & (curve["region"] != WORLD)]
    for region in sorted(walk["region"].unique()):
        parts = []
        line_up = "no Medium figure"
        for year in years:
            walk_gt = walk[(walk["region"] == region) & (walk["year"] == year)]["co2_gt"]
            text = f"{year} walk {format_number(float(walk_gt.iloc[0]), 2) if len(walk_gt) else '-'}"
            if medium_regions is not None:
                rows = medium_regions[(medium_regions["region"] == region) & (medium_regions["year"] == year)]
                text += f", Medium {format_number(float(rows['co2_gt'].iloc[0]), 2) if len(rows) else '-'}"
                line_up = str(rows["line_up"].iloc[0]) if len(rows) else line_up
            parts.append(text)
        suffix = f" (line up: {line_up})" if medium_regions is not None else ""
        lines.append(f"  {region}{suffix}: " + "; ".join(parts))
    return lines


def world_co2(curve: pd.DataFrame, run: str, year: int) -> float:
    """One run's world CO2 at one snapshot year, or NaN where the curve has no such row."""
    rows = curve[(curve["run"] == run) & (curve["region"] == WORLD) & (curve["year"] == year)]
    return float(rows["co2_gt"].iloc[0]) if len(rows) else float("nan")


def step_weights(curve: pd.DataFrame, years: Collection[int] = WEIGHT_YEARS) -> pd.DataFrame:
    """Each step's weight: the world CO2 of ``without_<step>`` minus that of ``walk``, in Gt, by step and year.

    Positive means the step lowers CO2: take it out and the world emits more.
    """
    rows = [
        {
            "step": step,
            "year": year,
            "weight_gt": world_co2(curve, f"without_{step}", year) - world_co2(curve, WALK_RUN, year),
        }
        for step in STEPS
        for year in years
    ]
    return pd.DataFrame(rows)


def total_fall(curve: pd.DataFrame, year: int) -> float:
    """The walk's total fall at ``year``: growth_only minus walk, world, in Gt."""
    return world_co2(curve, GROWTH_RUN, year) - world_co2(curve, WALK_RUN, year)


def weights_lines(curve: pd.DataFrame, years: Collection[int] = WEIGHT_YEARS) -> list[str]:
    """Section 4: the weight of each step, their sum, and the total fall, so the reader sees the interaction."""
    lines = [
        "4. Each step's weight (world Gt: the walk with the step left out, minus the walk; "
        "positive = the step lowers CO2)"
    ]
    weights = step_weights(curve, years)
    if weights["weight_gt"].isna().all():
        return [*lines, f"  The leave-one-out runs are not in the curve. {RUN_HINT}"]
    for step in STEPS:
        figures = ", ".join(
            f"{year} {weights[(weights['step'] == step) & (weights['year'] == year)]['weight_gt'].iloc[0]:+.1f}"
            for year in years
        )
        lines.append(f"  {step}: {figures}")
    sums = {year: float(weights[weights["year"] == year]["weight_gt"].sum()) for year in years}
    lines.append("  Sum of the steps: " + ", ".join(f"{year} {sums[year]:+.1f}" for year in years))
    lines.append(
        "  Total fall (growth only minus walk): "
        + ", ".join(f"{year} {total_fall(curve, year):+.1f}" for year in years)
    )
    lines.append("  The two differ by what the steps do together; the sum is not the fall.")
    return lines


def placeholder_share(curve: pd.DataFrame, year: int, placeholder_steps: Collection[str] = PLACEHOLDER_STEPS) -> float:
    """The share of the total fall carried by the steps resting on placeholders, by their leave-one-out weights."""
    weights = step_weights(curve, (year,)).set_index("step")["weight_gt"]
    return float(weights[list(placeholder_steps)].sum()) / total_fall(curve, year)


def crude_lines(curve: pd.DataFrame, years: Collection[int] = WEIGHT_YEARS) -> list[str]:
    """Section 5: how much of the fall from the growth-only curve rests on rows marked ``placeholder``."""
    lines = ["5. How much is still crude (the fall from the growth-only curve)"]
    if pd.isna(total_fall(curve, max(years))) or step_weights(curve, years)["weight_gt"].isna().all():
        return [*lines, f"  The growth-only and leave-one-out runs are not in the curve. {RUN_HINT}"]
    for year in years:
        weights = step_weights(curve, (year,)).set_index("step")["weight_gt"]
        names = " and ".join(PLACEHOLDER_STEPS)
        lines.append(
            f"  {year}: total fall {total_fall(curve, year):.1f} Gt; steps with placeholder rows ({names}) "
            f"carry {weights[list(PLACEHOLDER_STEPS)].sum():.1f} Gt, {placeholder_share(curve, year):.0%}"
        )
        lines.append(f"    electricity_mix {weights[ELECTRICITY_MIX]:+.1f} Gt: {MIX_LABEL}")
    lines.append("  Weights are leave-one-out and interact, so shares need not add to 100%.")
    return lines


def changed_lines() -> list[str]:
    """Section 6: a pointer; the session that runs the scoreboard writes what changed in the plan."""
    return [
        "6. What changed since the last scoreboard: written in the plan by the session that runs it "
        "(docs/plans/03-baseline-walk.md, The scoreboard)."
    ]


def kwh_per_person_day(
    electricity: pd.DataFrame, economy: pd.DataFrame, years: Collection[int] = PER_PERSON_YEARS
) -> pd.DataFrame:
    """Electricity generated per person per day, in kWh, by region and for the world: TWh x 1e9 / (people x 365).

    Args:
        electricity: ``walk_electricity.csv``; only run ``walk`` is read.
        economy: GDP and population by region and year; the world's people are the regions' sum.
        years: The years to give.

    Returns:
        Columns ``region``, ``year``, ``twh``, ``people`` and ``kwh_per_person_day``, for the
        years the file holds.
    """
    generated = electricity[(electricity["run"] == WALK_RUN) & electricity["year"].isin(list(years))]
    generated = generated[generated["region"] != WORLD]
    people = economy[economy["variable"] == "Population"].set_index(["region", "year"])["value"]
    rows = []
    for year in sorted(set(years) & set(generated["year"])):
        by_region = generated[generated["year"] == year].set_index("region")["twh"]
        totals = by_region.to_dict() | {WORLD: float(by_region.sum())}
        for region, twh in totals.items():
            count = float(people.xs(year, level="year").sum()) if region == WORLD else float(people.loc[(region, year)])
            rows.append(
                {
                    "region": region,
                    "year": year,
                    "twh": twh,
                    "people": count,
                    "kwh_per_person_day": twh * 1e9 / (count * DAYS_PER_YEAR),
                }
            )
    return pd.DataFrame(rows)


def physical_lines(
    electricity: pd.DataFrame | None, economy: pd.DataFrame, years: Collection[int] = PER_PERSON_YEARS
) -> list[str]:
    """Section 7: electricity per person per day by region, beside MacKay's figures for Britain."""
    lines = ["7. The physical check: electricity generated, kWh per person per day"]
    if electricity is None:
        return [*lines, f"  {ELECTRICITY_FILE} is not in the worlds folder. {RUN_HINT}"]
    table = kwh_per_person_day(electricity, economy, years)
    for region in [*sorted(set(table["region"]) - {WORLD}), WORLD]:
        rows = table[table["region"] == region].set_index("year")["kwh_per_person_day"]
        lines.append(
            f"  {region}: " + ", ".join(f"{year} {rows.loc[year]:.1f}" for year in years if year in rows.index)
        )
    lines.append(
        f"  MacKay (Sustainable Energy - Without the Hot Air): Britain's electricity {MACKAY_BRITAIN_KWH}; "
        f"his plans for an electrified Britain {MACKAY_ELECTRIFIED_KWH}."
    )
    lines.append("  Up to 2025 generation is observed (Ember); after 2025 it is the need the walk works out.")
    return lines


def materials_lines(
    tonnes: pd.DataFrame | None,
    economy: pd.DataFrame,
    comparison: pd.DataFrame,
    years: Collection[int] = PER_PERSON_YEARS,
) -> list[str]:
    """Section 7, continued: steel and cement made, kg per person per year, and world tonnes beside Medium.

    Args:
        tonnes: Mt made by (region, material) and year, or None if the step has not run.
        economy: GDP and population by region and year.
        comparison: The hand-entered comparison table; only Medium's production rows are read.
        years: The years to give.
    """
    if tonnes is None:
        return ["  Steel and cement: no tonnes to show."]
    people = economy[economy["variable"] == "Population"].pivot(index="region", columns="year", values="value")
    lines = []
    for material in (STEEL, CEMENT):
        made = tonnes.xs(material, level="material")
        lines.append(f"  {material.capitalize()} made, kg per person per year (made there, not used there):")
        for region in made.index:
            lines.append("    " + materials_entry(region, made.loc[region], people.loc[region], years))
        lines.append("    " + materials_entry(WORLD, made.sum(), people.sum(), years))
        medium = comparison[
            (comparison["scenario"] == MEDIUM) & (comparison["variable"] == f"{material}_production")
        ].set_index("year")["value"]
        beside = ", ".join(
            f"{year} walk {made[year].sum():,.0f}, Medium {value:,.0f}" for year, value in medium.items()
        )
        lines.append(f"    World, Mt: {beside}")
    return lines


def materials_entry(name: str, tonnes: pd.Series, people: pd.Series, years: Collection[int]) -> str:
    """One region's kg per person at each year: Mt x 1e9 / people."""
    return f"{name}: " + ", ".join(f"{year} {tonnes[year] * 1e9 / people[year]:,.0f}" for year in years)


def path_lines(curve: pd.DataFrame, comparison: pd.DataFrame, economy: pd.DataFrame, record: dict) -> list[str]:
    """Section 2: the path, the run lines, the band, growth and warming."""
    lines = ["2. The path (Gt of CO2; Medium is the marker run, IMAGE 3.4)"]
    lines.extend(run_lines(record))
    lines.extend(format_path_row(row) for _, row in path_table(curve, comparison).iterrows())
    lines.extend(run_line(curve, run) for run in OTHER_RUNS if run in set(curve["run"]))
    lines.extend(band_lines(curve, economy, comparison))
    lines.extend(growth_lines(economy, comparison))
    lines.extend(warming_lines(curve, comparison))
    lines.extend(capture_removal_lines(curve))
    return lines


def scoreboard_report(
    curve: pd.DataFrame,
    comparison: pd.DataFrame,
    economy: pd.DataFrame,
    record: dict,
    walk_sectors: pd.DataFrame | None = None,
    sector_record: pd.DataFrame | None = None,
    electricity: pd.DataFrame | None = None,
    medium_regions: pd.DataFrame | None = None,
    tonnes: pd.DataFrame | None = None,
) -> str:
    """The scoreboard as text, in its seven sections.

    Args:
        curve: The walk's CO2 curve, every run.
        comparison: The hand-entered comparison table.
        economy: GDP and population by region and year, as run ``walk`` read them.
        record: The walk's record of its runs (stamp and GDP source of each).
        walk_sectors: ``walk_sectors.csv``, or None if the walk has not written it (section 1).
        sector_record: The committed sector record, for section 1.
        electricity: ``walk_electricity.csv``, or None if absent (section 7).
        medium_regions: Medium's regional figures, or None where the local file is absent (section 3).
        tonnes: Steel and cement made by region and year, or None if absent (section 7).
    """
    lines = [
        "THE SCOREBOARD",
        "A comparison, never an input: nothing here is tuned to the figures beside the walk.",
        "",
    ]
    if sector_record is None:
        sector_record = load_sector_co2()
    sections = [
        past_lines(walk_sectors, sector_record),
        path_lines(curve, comparison, economy, record),
        regions_lines(curve, medium_regions),
        weights_lines(curve),
        crude_lines(curve),
        changed_lines(),
        physical_lines(electricity, economy),
        materials_lines(tonnes, economy, comparison),
    ]
    for section in sections:
        lines.extend(section)
    return "\n".join(lines)


def load_walk_table(filename: str, worlds_path: Path | None = None) -> pd.DataFrame | None:
    """Read one of the walk's extra files from the worlds folder, or None if it is not there."""
    folder = worlds_path or Path(load_config()["data"]["worlds_path"])
    path = folder / filename
    return pd.read_csv(path) if path.exists() else None


def main() -> None:
    """Print the scoreboard for the walk's curve against the committed comparison table."""
    curve = load_walk_curve()
    record = load_walk_record()
    economy = load_economy(force_fallback=record["runs"][WALK_RUN]["gdp_source"] == GDP_SOURCE_FALLBACK)
    report = scoreboard_report(
        curve,
        load_comparison(),
        economy,
        record,
        walk_sectors=load_walk_table(SECTORS_FILE),
        sector_record=load_sector_co2(),
        electricity=load_walk_table(ELECTRICITY_FILE),
        medium_regions=load_medium_regions(),
        tonnes=load_materials_inputs(economy).tonnes,
    )
    print(report)


if __name__ == "__main__":
    main()
