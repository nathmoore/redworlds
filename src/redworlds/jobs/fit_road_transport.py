"""Fit how much road fuel a person burns against income, and test it on years held out.

The need is driving, but the record is fuel: CO2 from road transport by country
(CEDS). So the fit has one number more than electricity's (``jobs/country_need.py``): how much
less fuel the same driving takes each year. To 2022 electric vehicles were too few to matter
outside Norway and China, so all of the record is read as fuel vehicles.

Run with ``just fit-road-transport``. Needs the raw CEDS and Our World in Data files. It writes
``data/baseline/road_need.csv``.

References:
  - docs/design/how_we_predict_the_future.md — "Road transport"
  - docs/plans/03-baseline-walk.md — task 11
"""

from collections.abc import Collection, Mapping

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
from redworlds.jobs.prepare_electricity import write_with_header
from redworlds.jobs.prepare_materials import OWID_RAW
from redworlds.jobs.prepare_sector_co2 import CEDS_RAW, iso3_codes, load_ceds, year_columns
from redworlds.jobs.road_transport import ROAD_NEED, ROAD_TRANSPORT

CEDS_ROAD: str = "1A3b_Road"
SMALLEST_POPULATION: float = 1e7
RECORD_YEARS: range = range(1980, 2023)  # Maddison's income stops in 2022
KG_PER_KT: float = 1e6

EARLY_WINDOWS: tuple[tuple[int, int], ...] = ((1980, 1990), (1990, 2000), (2000, 2011), (1990, 2011))
WINDOWS: tuple[tuple[int, int], ...] = (
    (1980, 1990),
    (1990, 2000),
    (2000, 2011),
    (2011, 2022),
    (1990, 2022),
    (2000, 2022),
)
# 2019 and not 2022: the pandemic's dip was not over in every country.
HELD_OUT: tuple[int, int] = (2011, 2019)
GRID = CurveGrid(
    ceilings=(1500.0, 2000.0, 3000.0, 4000.0, 6000.0, 8000.0),
    half_incomes=(12000.0, 16000.0, 20000.0, 30000.0, 40000.0),
    steepnesses=(1.0, 1.25, 1.5, 2.0),
    fades=(0.0, 0.01, 0.02),
    yearly_falls=(0.0, 0.0025, 0.005, 0.0075, 0.01),
)


def country_record(
    ceds: pd.DataFrame,
    owid: pd.DataFrame,
    sectors: Collection[str] = (CEDS_ROAD,),
    smallest_kg_per_head: float = 0.0,
) -> CountryRecord:
    """Return kg of CO2 per head by country, for countries of ten million people or more.

    Args:
        ceds: The CEDS table, with a column for each year of the record.
        owid: Population and GDP by country and year.
        sectors: The CEDS sectors summed; road transport if not given.
        smallest_kg_per_head: Countries below this in any year are left out.
    """
    rows = ceds[ceds["sector"].isin(sectors)]
    wide = rows.groupby(iso3_codes(rows["country"]))[year_columns(RECORD_YEARS)].sum()
    wide.columns = list(RECORD_YEARS)
    burnt = wide.stack().rename("kt").rename_axis(["iso_code", "year"]).reset_index()
    joined = burnt.merge(owid[["iso_code", "year", "population", "gdp"]].dropna(), on=["iso_code", "year"])
    joined = joined[(joined["population"] >= SMALLEST_POPULATION) & (joined["kt"] > 0.0)]
    joined = joined.assign(
        need=joined["kt"] * KG_PER_KT / joined["population"], income=joined["gdp"] / joined["population"]
    )
    smallest = joined.groupby("iso_code")["need"].transform("min")
    return record_from_long(joined[smallest >= smallest_kg_per_head])


def ledger_rows(fitted: Fitted, test: Mapping[str, Errors]) -> pd.DataFrame:
    """Shape the fitted curve as ledger rows."""
    curve, curve_error = fitted.curve, next(iter(test.values()))
    source = (
        f"Best of a grid on countries of ten million people or more, 1980-2022 (error {fitted.score:.0%}, weighted by"
        f" CO2; {curve_error.weighted:.0%} on {HELD_OUT[0]}-{HELD_OUT[1]} when fitted to 2011)"
    )
    values = {
        "road_need_ceiling": (curve.ceiling, "kg of CO2 a head a year, all in fuel vehicles"),
        "road_need_half_income": (curve.half_income, "2011 international dollars a head"),
        "road_need_steepness": (curve.steepness, "exponent"),
        "road_need_gap_fade": (curve.gap_fade, "share of a region's gap to the curve closed a year"),
        "road_fuel_yearly_fall": (fitted.yearly_fall, "fall a year in fuel for the same driving"),
    }
    rows = [
        {
            "step": ROAD_TRANSPORT,
            "region": "World",
            "year": 2024,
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
    return pd.DataFrame(rows)


def main() -> None:
    """Fit the curve, print the held-out test and write the ledger."""
    record = country_record(
        load_ceds(CEDS_RAW, RECORD_YEARS),
        pd.read_csv(OWID_RAW, usecols=["iso_code", "year", "population", "gdp"]),
    )
    test = held_out_test(record, EARLY_WINDOWS, HELD_OUT, GRID)
    print_test(test, HELD_OUT)
    ranked = fit_curve(record, WINDOWS, GRID)
    print("Fitted on every window, best first (error weighted by CO2):")
    for fitted in ranked[:6]:
        print(f"  {fitted.score:.4f}  {fitted.curve}, fuel falls {fitted.yearly_fall:.2%} a year")
    write_with_header(
        ledger_rows(ranked[0], test),
        ROAD_NEED,
        "How much road fuel a person's driving takes against income, in the baseline walk after 2023, as if\n"
        "every vehicle burnt fuel: kg of CO2 a head = ceiling / (1 + (half_income / income) ** steepness), times\n"
        "the region's own gap to that curve in 2023, which fades (redworlds.engine.need), times the yearly fall\n"
        "in fuel for the same driving. Electric vehicles are taken off it afterwards (road_transport.csv).\n"
        "Written by redworlds.jobs.fit_road_transport from CEDS v_2025_03_18 (CC BY 4.0), the Maddison Project\n"
        "Database 2023 (CC BY 4.0) and UN population (CC BY 3.0 IGO). Do not edit by hand; re-run the job.",
    )
    print(f"Wrote {ROAD_NEED}")


if __name__ == "__main__":
    main()
