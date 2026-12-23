"""Fit how much electricity a person uses against income, and test it on years held out.

One curve for the world (``engine/need.py``): electricity per head rises with income and
levels off. Each country sits at its own distance from the curve, and that gap fades. The
curve and the fade are the best of a grid, scored on how well they carry each country from
one year of its record to a later one (``WINDOWS``), larger users counting for more.

It fits **changes**, not levels, because the walk uses it that way: a region leaves from its
observed 2025 and moves as its income does.

The job prints a test it does not fit to: the curve fitted on years to 2011, asked for 2022,
beside three simpler rules (electricity per head stays put; it grows with income; it keeps the
trend of 2000-2011 in electricity per unit of GDP). Then it writes the four numbers to
``data/baseline/electricity_demand.csv``.

Electricity here is generation, as everywhere in the walk: it includes what is lost in the
wires, and a country's exports.

Run with ``just fit-electricity-demand``. Needs the raw Ember and Our World in Data files.

References:
  - docs/design/how_we_predict_the_future.md — "Electricity use"
  - docs/plans/03-baseline-walk.md — task 10
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from itertools import product

import numpy as np
import pandas as pd

from redworlds.engine.need import NeedCurve, need_per_head
from redworlds.jobs.electricity_demand import DEMAND_LEDGER
from redworlds.jobs.prepare_electricity import EMBER_RAW, write_with_header
from redworlds.jobs.prepare_materials import OWID_RAW

STEP: str = "electricity_use"
TOTAL_GENERATION: str = "Total generation"
SMALLEST_POPULATION: float = 1e7
RECORD_YEARS: tuple[int, int] = (1990, 2022)  # Maddison's income stops in 2022

EARLY_WINDOWS: tuple[tuple[int, int], ...] = ((1990, 2000), (1995, 2005), (2000, 2011), (1990, 2011))
WINDOWS: tuple[tuple[int, int], ...] = ((1990, 2000), (2000, 2011), (2011, 2022), (1990, 2022), (2000, 2022))
HELD_OUT: tuple[int, int] = (2011, 2022)

CEILINGS: tuple[float, ...] = (6000.0, 8000.0, 10000.0, 12000.0, 16000.0, 20000.0)
HALF_INCOMES: tuple[float, ...] = (8000.0, 12000.0, 16000.0, 20000.0, 30000.0, 40000.0)
STEEPNESSES: tuple[float, ...] = (1.0, 1.25, 1.5, 1.75, 2.0, 2.5)
FADES: tuple[float, ...] = (0.0, 0.01, 0.02, 0.03)


@dataclass(frozen=True)
class CountryRecord:
    """Electricity per head (kWh), income per head and population, each year by country."""

    kwh: pd.DataFrame
    income: pd.DataFrame
    population: pd.DataFrame


def country_record(ember: pd.DataFrame, owid: pd.DataFrame) -> CountryRecord:
    """Join generation to population and income, for countries of ten million people or more."""
    totals = ember[(ember["Electricity source"] == TOTAL_GENERATION) & ember["ISO 3 code"].notna()]
    joined = totals.merge(
        owid[["iso_code", "year", "population", "gdp"]].dropna(),
        left_on=["ISO 3 code", "Year"],
        right_on=["iso_code", "year"],
    )
    joined = joined[
        joined["year"].between(*RECORD_YEARS)
        & (joined["population"] >= SMALLEST_POPULATION)
        & (joined["Generation (TWh)"] > 0.0)
    ]
    joined = joined.assign(
        kwh=joined["Generation (TWh)"] * 1e9 / joined["population"], income=joined["gdp"] / joined["population"]
    )
    wide = {name: joined.pivot(index="year", columns="iso_code", values=name) for name in ("kwh", "income")}
    population = joined.pivot(index="year", columns="iso_code", values="population")
    return CountryRecord(wide["kwh"], wide["income"], population)


def carried(record: CountryRecord, curve: NeedCurve, start: int, end: int) -> pd.Series:
    """Return each country's kWh per head in ``end`` as the curve carries it from ``start``."""
    gap = record.kwh.loc[start] / need_per_head(curve, record.income.loc[start])
    return need_per_head(curve, record.income.loc[end]) * gap ** ((1.0 - curve.gap_fade) ** (end - start))


def error(record: CountryRecord, predicted: pd.Series, end: int) -> tuple[float, float]:
    """Return (mean error over countries, mean error weighted by TWh); 0.1 is ten per cent either way."""
    actual = record.kwh.loc[end]
    known = predicted.notna() & actual.notna()
    ratio = np.exp(np.abs(np.log(predicted[known] / actual[known]))) - 1.0
    return float(ratio.mean()), float(np.average(ratio, weights=(actual * record.population.loc[end])[known]))


def fit_curve(record: CountryRecord, windows: Sequence[tuple[int, int]]) -> list[tuple[float, NeedCurve]]:
    """Return every curve of the grid with its mean TWh-weighted error over the windows, best first."""
    scored = []
    for ceiling, half_income, steepness, fade in product(CEILINGS, HALF_INCOMES, STEEPNESSES, FADES):
        curve = NeedCurve(ceiling, half_income, steepness, fade)
        errors = [error(record, carried(record, curve, start, end), end)[1] for start, end in windows]
        scored.append((float(np.mean(errors)), curve))
    return sorted(scored, key=lambda pair: pair[0])


def simple_rules(record: CountryRecord, start: int, end: int, trend_from: int = 2000) -> dict[str, pd.Series]:
    """Return what three simpler rules say each country uses per head in ``end``."""
    kwh, income = record.kwh, record.income
    growth = income.loc[end] / income.loc[start]
    trend = (kwh.loc[start] / income.loc[start]) / (kwh.loc[trend_from] / income.loc[trend_from])
    return {
        "per head stays put": kwh.loc[start],
        "grows with income": kwh.loc[start] * growth,
        f"trend in use per unit of GDP, {trend_from}-{start}, carried on": kwh.loc[start]
        * growth
        * trend ** ((end - start) / (start - trend_from)),
    }


def held_out_test(record: CountryRecord) -> dict[str, tuple[float, float]]:
    """Return {rule: errors} for 2022 from 2011: the curve fitted on years to 2011, and the simpler rules."""
    start, end = HELD_OUT
    _, early = fit_curve(record, EARLY_WINDOWS)[0]
    results = {"the curve, fitted to 2011": error(record, carried(record, early, start, end), end)}
    return results | {name: error(record, kwh, end) for name, kwh in simple_rules(record, start, end).items()}


def ledger_rows(curve: NeedCurve, fit_error: float, test: Mapping[str, tuple[float, float]]) -> pd.DataFrame:
    """Shape the fitted curve as ledger rows."""
    curve_error = next(iter(test.values()))
    source = (
        f"Best of a grid on countries of ten million people or more, 1990-2022 (error {fit_error:.0%}, weighted by TWh;"
        f" {curve_error[1]:.0%} on 2011-2022 when fitted to 2011)"
    )
    values = {
        "demand_ceiling": (curve.ceiling, "kWh a head a year"),
        "demand_half_income": (curve.half_income, "2011 international dollars a head"),
        "demand_steepness": (curve.steepness, "exponent"),
        "demand_gap_fade": (curve.gap_fade, "share of a region's gap to the curve closed a year"),
    }
    return pd.DataFrame(
        [
            {
                "step": STEP,
                "region": "World",
                "year": 2026,
                "variable": variable,
                "value": value,
                "unit": unit,
                "status": "provisional",
                "kind": "background",
                "tier": "committed",
                "source": source,
                "licence": "CC BY 4.0",
            }
            for variable, (value, unit) in values.items()
        ]
    )


def main() -> None:
    """Fit the curve, print the held-out test and write the ledger."""
    record = country_record(
        pd.read_csv(EMBER_RAW, low_memory=False),
        pd.read_csv(OWID_RAW, usecols=["iso_code", "year", "population", "gdp"]),
    )
    print("Held out: 2022 from 2011. Mean error by country; weighted by TWh")
    test = held_out_test(record)
    for name, (mean, weighted) in test.items():
        print(f"  {name}: {mean:.0%}; {weighted:.0%}")
    ranked = fit_curve(record, WINDOWS)
    print("Fitted on every window, best first (error weighted by TWh):")
    for score, curve in ranked[:6]:
        print(f"  {score:.4f}  {curve}")
    score, best = ranked[0]
    write_with_header(
        ledger_rows(best, score, test),
        DEMAND_LEDGER,
        "How much electricity a person uses against income, in the baseline walk after 2025:\n"
        "kWh a head = ceiling / (1 + (half_income / income) ** steepness), times the region's own gap\n"
        "to that curve in 2025, which fades (redworlds.engine.need). Electricity is generation.\n"
        "Written by redworlds.jobs.fit_electricity_demand from Ember yearly electricity data (CC BY 4.0),\n"
        "the Maddison Project Database 2023 (CC BY 4.0) and UN population (CC BY 3.0 IGO). Do not edit by hand.",
    )
    print(f"Wrote {DEMAND_LEDGER}")


if __name__ == "__main__":
    main()
