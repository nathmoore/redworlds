"""Fit how industry's fuel moves with income, and test what other fuel follows, on country histories.

Industry here is all but steel and cement, which the walk makes by tonnes. The curve and the test on years
held out are ``jobs/country_need.py``'s, shared with electricity, road fuel, buildings and flying. The fit gives a pair:
how the fuel rises with income, and how much less the same goods take each year. The fall holds everything that
cut industry's CO2 per head at a given income: better machines, coal giving way to gas and electricity, and work
moving to services or abroad.

Heat plants, farms, railways and pipelines, and waste follow the number of people in the walk, which has nothing to fit.
This job prints how that rule does against a curve on the same years.

Run with ``just fit-other-fuel``. Needs the raw CEDS and OWID files (``data/README.md``).

References:
  - docs/design/how_we_predict_the_future.md — "8. The rest of industry, and other fuel"
"""

from collections.abc import Mapping

import pandas as pd

from redworlds.jobs.country_need import CurveGrid, Errors, Fitted, fit_curve, held_out_test, print_test
from redworlds.jobs.fit_road_transport import EARLY_WINDOWS, HELD_OUT, RECORD_YEARS, WINDOWS, country_record
from redworlds.jobs.other_fuel import OTHER_FUEL, OTHER_FUEL_NEED, PER_PERSON
from redworlds.jobs.prepare_electricity import write_with_header
from redworlds.jobs.prepare_materials import CEDS_MINERALS_SECTORS, CEDS_STEEL_SECTORS, OWID_RAW
from redworlds.jobs.prepare_sector_co2 import (
    CEDS_RAW,
    INDUSTRY_FUEL,
    INDUSTRY_PROCESSES,
    load_ceds,
    load_ceds_concordance,
)

CEDS_CEMENT_PROCESS: str = "2A1_Cement-production"
MADE_BY_TONNES: tuple[str, ...] = (*CEDS_STEEL_SECTORS, *CEDS_MINERALS_SECTORS, CEDS_CEMENT_PROCESS)
# Below this in any year a country's record is close to nothing, and its ratios are noise.
SMALLEST_KG_PER_HEAD: float = 50.0
SMALLEST_PER_PERSON_KG: float = 5.0
GRID = CurveGrid(
    ceilings=(1.0,),  # cancels out: every country keeps its own distance
    half_incomes=(1000.0, 2000.0, 3000.0, 5000.0, 8000.0, 12000.0, 20000.0, 40000.0, 80000.0),
    steepnesses=(1.0, 1.5, 2.0),
    fades=(0.0,),
    yearly_falls=(0.0, 0.0025, 0.005, 0.0075, 0.01, 0.0125, 0.015, 0.02, 0.025, 0.03),
)
RATE_CHANGE_YEAR: int = 2050
HALF_RATE_SOURCE: str = "Half the rate before 2050: plan 03's fallback for a lever with no mechanism (R17)"


def sectors_of(groups: tuple[str, ...], concordance: Mapping[str, str]) -> tuple[str, ...]:
    """Return the CEDS sectors of the record's groups, without those of steel and cement."""
    return tuple(sector for sector, group in concordance.items() if group in groups and sector not in MADE_BY_TONNES)


def ledger_rows(fitted: Fitted, test: Mapping[str, Errors]) -> pd.DataFrame:
    """Shape the fitted curve and the yearly fall, before and after 2050, as ledger rows."""
    curve, others = test["the curve"], test["per head stays put"]
    source = (
        f"Best of a grid on countries of ten million people or more that emit {SMALLEST_KG_PER_HEAD:.0f} kg a head or"
        f" more, 1980-2022 (error {fitted.score:.0%}, weighted by CO2; {curve.weighted:.0%} on"
        f" {HELD_OUT[0]}-{HELD_OUT[1]} when fitted to 2011, where no change per head gives {others.weighted:.0%})"
    )
    dollars, a_year = "2011 international dollars a head", "change a year"
    half = -fitted.yearly_fall / 2.0
    rows = [
        (2024, "industry_need_half_income", fitted.curve.half_income, dollars, "provisional", source),
        (2024, "industry_need_steepness", fitted.curve.steepness, "exponent", "provisional", source),
        (2023, "industry_fuel_rate", -fitted.yearly_fall, a_year, "provisional", source),
        (RATE_CHANGE_YEAR, "industry_fuel_rate", half, a_year, "placeholder", HALF_RATE_SOURCE),
    ]
    table = pd.DataFrame(rows, columns=["year", "variable", "value", "unit", "status", "source"])
    table = table.assign(step=OTHER_FUEL, region="World", kind="background", tier="committed", licence="CC BY 4.0")
    order = ["step", "region", "year", "variable", "value", "unit", "status", "kind", "tier", "source", "licence"]
    return table[order]


def main() -> None:
    """Fit industry's curve, print every test and write the ledger."""
    ceds = load_ceds(CEDS_RAW, RECORD_YEARS)
    owid = pd.read_csv(OWID_RAW, usecols=["iso_code", "year", "population", "gdp"])
    concordance = load_ceds_concordance()
    for use in PER_PERSON:
        record = country_record(ceds, owid, sectors_of((use,), concordance), SMALLEST_PER_PERSON_KG)
        print(f"\n{use}, {record.need.shape[1]} countries")
        print_test(held_out_test(record, EARLY_WINDOWS, HELD_OUT, GRID), HELD_OUT)

    sectors = sectors_of((INDUSTRY_FUEL, INDUSTRY_PROCESSES), concordance)
    record = country_record(ceds, owid, sectors, SMALLEST_KG_PER_HEAD)
    test = held_out_test(record, EARLY_WINDOWS, HELD_OUT, GRID)
    print(f"\nIndustry other than steel and cement, {record.need.shape[1]} countries")
    print_test(test, HELD_OUT)
    ranked = fit_curve(record, WINDOWS, GRID)
    print("Fitted on every window, best first (error weighted by CO2):")
    for fitted in ranked[:6]:
        print(f"  {fitted.score:.4f}  {fitted.curve}, fuel falls {fitted.yearly_fall:.2%} a year")
    write_with_header(
        ledger_rows(ranked[0], test),
        OTHER_FUEL_NEED,
        "How the CO2 of industry other than steel and cement moves with income, in the baseline walk after 2023: kg a\n"
        "head = the region's own 2023 level, times the change since in 1 / (1 + (half_income / income) **\n"
        "steepness), times the change a year in fuel for the same goods (industry_fuel_rate, from the row's year to\n"
        "the next row's; -0.02 is a fall of 2% a year). Read by redworlds.jobs.other_fuel.\n"
        "Written by redworlds.jobs.fit_other_fuel from CEDS v_2025_03_18 (CC BY 4.0), the Maddison Project\n"
        "Database 2023 (CC BY 4.0) and UN population (CC BY 3.0 IGO). Do not edit by hand; re-run the job.",
    )
    print(f"Wrote {OTHER_FUEL_NEED}")


if __name__ == "__main__":
    main()
