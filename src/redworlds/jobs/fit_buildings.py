"""Fit how much fuel a person's home and services burn against income, and test it on years held out.

The record is fuel, not comfort: CO2 from homes and services by country (CEDS). Climate sets most of
the difference between countries, so each keeps its own distance from the curve for good: a fade would
send India toward Russia's heating. What is fitted is how the fuel moves with income, and the fall
each year for the same comfort: better buildings and boilers, coal giving way to gas, and the heating that
moved to electricity or to heat networks.

Run with ``just fit-buildings``. Needs the raw CEDS and Our World in Data files. It writes
``data/baseline/buildings_need.csv``.

References:
  - docs/design/how_we_predict_the_future.md — "Buildings"
  - docs/plans/03-baseline-walk.md — task 12
"""

from collections.abc import Mapping

import pandas as pd

from redworlds.jobs.buildings import BUILDINGS_NEED, BUILDINGS_STEP
from redworlds.jobs.country_need import CurveGrid, Errors, Fitted, fit_curve, held_out_test, print_test
from redworlds.jobs.fit_road_transport import EARLY_WINDOWS, HELD_OUT, RECORD_YEARS, WINDOWS, country_record
from redworlds.jobs.prepare_electricity import write_with_header
from redworlds.jobs.prepare_materials import OWID_RAW
from redworlds.jobs.prepare_sector_co2 import CEDS_RAW, load_ceds

CEDS_BUILDINGS: tuple[str, ...] = ("1A4a_Commercial-institutional", "1A4b_Residential")
# Below this in any year a country's record is close to nothing, and its ratios are noise.
SMALLEST_KG_PER_HEAD: float = 10.0
GRID = CurveGrid(
    ceilings=(1.0,),  # cancels out: every country keeps its own distance
    half_incomes=(500.0, 1000.0, 2000.0, 3000.0, 5000.0, 8000.0, 12000.0, 20000.0),
    steepnesses=(1.0, 1.5, 2.0),
    fades=(0.0,),
    yearly_falls=(0.0, 0.0025, 0.005, 0.0075, 0.01, 0.0125, 0.015, 0.02),
)


def ledger_rows(fitted: Fitted, test: Mapping[str, Errors]) -> pd.DataFrame:
    """Shape the fitted curve as ledger rows."""
    curve, others = test["the curve"], test["per head stays put"]
    source = (
        f"Best of a grid on countries of ten million people or more that burn {SMALLEST_KG_PER_HEAD:.0f} kg a head or"
        f" more, 1980-2022 (error {fitted.score:.0%}, weighted by CO2; {curve.weighted:.0%} on"
        f" {HELD_OUT[0]}-{HELD_OUT[1]} when fitted to 2011, where no change per head gives {others.weighted:.0%})"
    )
    values = {
        "buildings_need_half_income": (fitted.curve.half_income, "2011 international dollars a head"),
        "buildings_need_steepness": (fitted.curve.steepness, "exponent"),
        "buildings_fuel_yearly_fall": (fitted.yearly_fall, "fall a year in fuel for the same comfort"),
    }
    return pd.DataFrame(
        [
            {
                "step": BUILDINGS_STEP,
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
    )


def main() -> None:
    """Fit the curve, print the held-out test and write the ledger."""
    record = country_record(
        load_ceds(CEDS_RAW, RECORD_YEARS),
        pd.read_csv(OWID_RAW, usecols=["iso_code", "year", "population", "gdp"]),
        CEDS_BUILDINGS,
        SMALLEST_KG_PER_HEAD,
    )
    test = held_out_test(record, EARLY_WINDOWS, HELD_OUT, GRID)
    print_test(test, HELD_OUT)
    ranked = fit_curve(record, WINDOWS, GRID)
    print("Fitted on every window, best first (error weighted by CO2):")
    for fitted in ranked[:6]:
        print(f"  {fitted.score:.4f}  {fitted.curve}, fuel falls {fitted.yearly_fall:.2%} a year")
    write_with_header(
        ledger_rows(ranked[0], test),
        BUILDINGS_NEED,
        "How the fuel burnt in homes and services moves with income, in the baseline walk after 2023: kg of CO2 a\n"
        "head = the region's own 2023 level, times the change since in 1 / (1 + (half_income / income) **\n"
        "steepness), times the yearly fall in fuel for the same comfort. Heating that moves off fuel after 2050\n"
        "is taken off it afterwards (buildings.csv).\n"
        "Written by redworlds.jobs.fit_buildings from CEDS v_2025_03_18 (CC BY 4.0), the Maddison Project\n"
        "Database 2023 (CC BY 4.0) and UN population (CC BY 3.0 IGO). Do not edit by hand; re-run the job.",
    )
    print(f"Wrote {BUILDINGS_NEED}")


if __name__ == "__main__":
    main()
