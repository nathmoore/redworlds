"""The scoreboard: the walk's CO2 path, printed beside the published figures it is checked against.

One short report in a fixed form, so that two rounds of work can be set side by side. This
file starts it: section 2, "The path". The other five sections are named and print "not
built yet".

Reads:

- ``<worlds_path>/walk_co2.csv``, written by the walk job: columns ``run, year, region,
  co2_gt``. ``run`` is ``walk`` for the full walk on the default economy inputs,
  ``walk_fallback_gdp`` for the same walk on the committed fallback GDP, and
  ``growth_only`` for growth alone with electricity held at 2025 (the curve each later
  step is measured against); ``region`` is a game region or ``World``. Years are the
  snapshot years (2011, 2015, 2019, 2025, then every five years to 2100). Beside it,
  ``walk_co2.json`` gives each run's stamp, steps and GDP source.
- ``data/baseline/comparison.csv``, hand-entered: CMIP7 Medium, the IEA's Current Policies
  Scenario and the post-2050 band. It is a comparison and never an input to the walk.
- The economy table, through ``load_economy``, for the walk's world GDP and population.

The walk's GDP is a sum of countries at market exchange rates (constant 2015 US$); the
published figures are at purchasing power parity. The units differ, so GDP is compared by
its growth, not its level.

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
from pathlib import Path

import numpy as np
import pandas as pd

from redworlds.config import load_config
from redworlds.jobs.prepare_economy import GDP_SOURCE_FALLBACK, load_economy
from redworlds.jobs.prepare_electricity import BASELINE_DATA

COMPARISON_CSV = BASELINE_DATA / "comparison.csv"
CURVE_FILE = "walk_co2.csv"
RECORD_FILE = "walk_co2.json"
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
IEA_CPS = "IEA CPS 2025"
BAND = "Frozen-policy band"

FIRST_CUMULATIVE_YEAR = 2024
LAST_YEAR = 2100

# Warming on a CO2-only basis. 1.27 C in 2023 is the marker workbook's median (MAGICC);
# 0.45 C per 1,000 Gt is IPCC AR6 WG1 (SPM D.1.1), likely range 0.27 to 0.63.
TEMPERATURE_2023_C = 1.27
WARMING_PER_1000_GT = 0.45
WARMING_PER_1000_GT_LOW = 0.27
WARMING_PER_1000_GT_HIGH = 0.63

NOT_BUILT_SECTIONS = {
    1: "The past",
    3: "The regions",
    4: "Each step's weight",
    5: "How much is still crude",
    6: "What changed since the last scoreboard",
}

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
    """The IEA's printed world GDP growth (per cent a year, PPP) for a period such as ``2024-35``."""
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
    for start, end, period in ((2025, 2035, "2024-35"), (2035, 2050, "2035-50")):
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


def run_line(curve: pd.DataFrame, run: str) -> str:
    """One other run's world CO2 at 2030, 2050 and 2100, on one line."""
    yearly = yearly_curve(curve, run=run)
    figures = ", ".join(f"{year} {format_number(float(yearly.loc[year]))}" for year in (2030, 2050, LAST_YEAR))
    return f"  Run {run} ({OTHER_RUNS[run]}), world {FOSSIL_BOUNDARY}, Gt: {figures}"


def scoreboard_report(curve: pd.DataFrame, comparison: pd.DataFrame, economy: pd.DataFrame, record: dict) -> str:
    """The scoreboard as text: section 2 in full, the other five as one line each.

    Args:
        curve: The walk's CO2 curve, both runs.
        comparison: The hand-entered comparison table.
        economy: GDP and population by region and year, as run ``walk`` read them.
        record: The walk's record of its runs (stamp and GDP source of each).
    """
    lines = [
        "THE SCOREBOARD",
        "A comparison, never an input: nothing here is tuned to the figures beside the walk.",
        "",
    ]
    path = path_table(curve, comparison)
    for number in range(1, 7):
        if number in NOT_BUILT_SECTIONS:
            lines.append(f"{number}. {NOT_BUILT_SECTIONS[number]}: not built yet (task 8)")
            continue
        lines.append("2. The path (Gt of CO2; Medium is the marker run, IMAGE 3.4)")
        lines.extend(run_lines(record))
        lines.extend(format_path_row(row) for _, row in path.iterrows())
        lines.extend(run_line(curve, run) for run in OTHER_RUNS if run in set(curve["run"]))
        lines.extend(band_lines(curve, economy, comparison))
        lines.extend(growth_lines(economy, comparison))
        lines.extend(warming_lines(curve, comparison))
    return "\n".join(lines)


def main() -> None:
    """Print the scoreboard for the walk's curve against the committed comparison table."""
    curve = load_walk_curve()
    record = load_walk_record()
    economy = load_economy(force_fallback=record["runs"][WALK_RUN]["gdp_source"] == GDP_SOURCE_FALLBACK)
    print(scoreboard_report(curve, load_comparison(), economy, record))


if __name__ == "__main__":
    main()
