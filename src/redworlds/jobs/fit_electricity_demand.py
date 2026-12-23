"""Fit how much electricity a person uses against income, and test it on years held out.

One curve for the world (``engine/need.py``): electricity per head rises with income and
levels off. How it is fitted and tested is in ``jobs/country_need.py``.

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

from collections.abc import Mapping

import pandas as pd

from redworlds.jobs.country_need import (
    CountryRecord,
    CurveGrid,
    Errors,
    Fitted,
    fit_curve,
    held_out_test,
    print_test,
    record_from_long,
)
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
GRID = CurveGrid(
    ceilings=(6000.0, 8000.0, 10000.0, 12000.0, 16000.0, 20000.0),
    half_incomes=(8000.0, 12000.0, 16000.0, 20000.0, 30000.0, 40000.0),
    steepnesses=(1.0, 1.25, 1.5, 1.75, 2.0, 2.5),
    fades=(0.0, 0.01, 0.02, 0.03),
)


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
        need=joined["Generation (TWh)"] * 1e9 / joined["population"], income=joined["gdp"] / joined["population"]
    )
    return record_from_long(joined)


def ledger_rows(fitted: Fitted, test: Mapping[str, Errors]) -> pd.DataFrame:
    """Shape the fitted curve as ledger rows."""
    curve, curve_error = fitted.curve, next(iter(test.values()))
    source = (
        f"Best of a grid on countries of ten million people or more, 1990-2022 (error {fitted.score:.0%}, weighted"
        f" by TWh; {curve_error.weighted:.0%} on 2011-2022 when fitted to 2011)"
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
    test = held_out_test(record, EARLY_WINDOWS, HELD_OUT, GRID)
    print_test(test, HELD_OUT)
    ranked = fit_curve(record, WINDOWS, GRID)
    print("Fitted on every window, best first (error weighted by TWh):")
    for fitted in ranked[:6]:
        print(f"  {fitted.score:.4f}  {fitted.curve}")
    write_with_header(
        ledger_rows(ranked[0], test),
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
