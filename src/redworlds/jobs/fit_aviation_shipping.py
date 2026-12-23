"""Fit flying and freight against income, and share international trips out between regions.

**Flying.** The record gives domestic flights by country and international ones for the world only, so the
curve is fitted on countries' domestic flights and then tried on something it has not seen: the world's
flights of both kinds, carried back and forth from 2011 by region.

**Freight.** Ships serve whoever trades, so there is one series, the world's, and two numbers to it: how
freight follows the world's GDP, and the fall each year in fuel for the same freight.

**Shares of the international.** The table counts a region's airlines and ships whole. Each region's
share is what the table gives it in 2011, at the record's scale, less its domestic trips in the record.

Run with ``just fit-aviation-shipping``. Needs the raw CEDS and Our World in Data files and the cached
base-year table. It writes ``data/baseline/aviation_shipping_need.csv``.

References:
  - docs/design/how_we_predict_the_future.md — "Aviation and shipping"
  - docs/plans/03-baseline-walk.md — task 17
"""

from collections.abc import Sequence
from itertools import product
from typing import NamedTuple

import numpy as np
import pandas as pd

from redworlds.engine.need import need_per_head
from redworlds.jobs.aviation_shipping import (
    AVIATION_SHIPPING,
    AVIATION_SHIPPING_NEED,
    BASE_YEAR,
    INTERNATIONAL,
)
from redworlds.jobs.country_need import CurveGrid, Fitted, Window, fit_curve, held_out_test, print_test
from redworlds.jobs.fit_road_transport import EARLY_WINDOWS, HELD_OUT, RECORD_YEARS, country_record
from redworlds.jobs.prepare_electricity import load_country_regions, write_with_header
from redworlds.jobs.prepare_materials import OWID_RAW
from redworlds.jobs.prepare_sector_co2 import (
    AVIATION,
    CEDS_RAW,
    SHIPPING,
    WORLD,
    load_ceds,
    load_sector_co2,
    record_by_region,
    year_columns,
)
from redworlds.jobs.sector_groups import group_co2_gt, load_sector_concordance
from redworlds.jobs.walk_baseline import load_walk_base

DOMESTIC_FLIGHTS: str = "1A3aii_Domestic-aviation"
ALL_FLIGHTS: tuple[str, ...] = (DOMESTIC_FLIGHTS, "1A3ai_International-aviation")
ALL_SHIPS: tuple[str, ...] = ("1A3di_International-shipping", "1A3dii_Domestic-navigation")
# Below this in any year a country's domestic flights are close to nothing, and its ratios are noise.
SMALLEST_KG_PER_HEAD: float = 1.0
# To 2019: the pandemic grounded aircraft after it.
WINDOWS: tuple[Window, ...] = ((1980, 1990), (1990, 2000), (2000, 2011), (2011, 2019), (1990, 2019), (2000, 2019))
SEA_WINDOWS: tuple[Window, ...] = ((1980, 1990), (1990, 2000), (2000, 2011), (2011, 2019), (1990, 2019), (1980, 2019))
GRID = CurveGrid(
    ceilings=(1.0,),  # cancels out: every country keeps its own distance
    half_incomes=(5000.0, 10000.0, 20000.0, 40000.0, 80000.0, 200000.0),
    steepnesses=(0.5, 0.75, 1.0, 1.5, 2.0, 2.5, 3.0),
    fades=(0.0,),
    yearly_falls=(0.0, 0.005, 0.01, 0.015, 0.02, 0.025),
)
ELASTICITIES: tuple[float, ...] = tuple(round(0.1 * step, 1) for step in range(3, 16))
SEA_FALLS: tuple[float, ...] = (0.0, 0.005, 0.01, 0.015, 0.02)
MT_PER_KT: float = 1e-3
MT_PER_GT: float = 1e3


class Freight(NamedTuple):
    """One candidate for ships: its mean error over the windows, freight's power of GDP, and the fall in fuel."""

    score: float
    elasticity: float
    yearly_fall: float


def world_series(ceds: pd.DataFrame, sectors: Sequence[str]) -> pd.Series:
    """Return the world's CO2 in Mt by year for some CEDS sectors, every row summed."""
    total = ceds[ceds["sector"].isin(sectors)][year_columns(RECORD_YEARS)].sum() * MT_PER_KT
    return pd.Series(total.to_numpy(), index=list(RECORD_YEARS))


def fit_freight(ships: pd.Series, gdp: pd.Series, windows: Sequence[Window]) -> list[Freight]:
    """Return every pair of freight's power of GDP and the fall in fuel, best first."""
    ranked = []
    for elasticity, fall in product(ELASTICITIES, SEA_FALLS):
        errors = [
            abs(
                np.log(
                    ships[start] * (gdp[end] / gdp[start]) ** elasticity * (1.0 - fall) ** (end - start) / ships[end]
                )
            )
            for start, end in windows
        ]
        ranked.append(Freight(float(np.mean(errors)), elasticity, fall))
    return sorted(ranked)


def international_shares(table_mt: pd.Series, domestic_mt: pd.Series, international_mt: float) -> pd.Series:
    """Return each region's share of the world's international trips in the base year.

    Args:
        table_mt: {region: CO2 of its airlines, or its ships, in the table}, every trip together.
        domestic_mt: {region: CO2 of its domestic trips in the record}.
        international_mt: The record's international trips, the world together.
    """
    at_record_scale = table_mt * (float(domestic_mt.sum()) + international_mt) / float(table_mt.sum())
    left = (at_record_scale - domestic_mt).clip(lower=0.0)
    return left / float(left.sum())


def world_backtest(
    fitted: Fitted, flights: pd.Series, by_region: pd.DataFrame, shares: pd.Series, years: Sequence[int]
) -> dict[int, float]:
    """Return {year: predicted over actual} for the world's flights, carried from the base year by region.

    Args:
        fitted: The curve and yearly fall, fitted on domestic flights.
        flights: The world's flights in Mt by year, domestic and international.
        by_region: ``population`` and ``income`` by year, a column for each (variable, region).
        shares: {region: share of the world's flights in the base year}.
        years: The years to test.
    """
    income, people = by_region["income"], by_region["population"]
    need = income.apply(lambda column: need_per_head(fitted.curve, column)) * people
    index = (need / need.loc[BASE_YEAR] * shares).sum(axis="columns")
    return {
        year: float(index[year] * (1.0 - fitted.yearly_fall) ** (year - BASE_YEAR) * flights[BASE_YEAR] / flights[year])
        for year in years
    }


def region_drivers(owid: pd.DataFrame) -> pd.DataFrame:
    """Return population and income by year for each game region, from the country table."""
    rows = owid.dropna(subset=["iso_code", "population", "gdp"])
    rows = rows.assign(region=rows["iso_code"].map(load_country_regions())).dropna(subset=["region"])
    wide = rows.groupby(["region", "year"])[["population", "gdp"]].sum().unstack("region")
    return pd.concat({"population": wide["population"], "income": wide["gdp"] / wide["population"]}, axis="columns")


def ledger_rows(flying: Fitted, ships: Freight, shares: dict[str, pd.Series], air_source: str) -> pd.DataFrame:
    """Shape the fitted numbers and the shares as ledger rows."""
    sea_source = (
        f"Best of a grid on the world's ships, 1980-2019 (error {ships.score:.0%}), taken together with a fall of"
        f" {ships.yearly_fall:.1%} a year in fuel for the same freight; world GDP from the Maddison Project"
    )
    share_source = (
        "The region's airlines or ships in the 2011 table (EXIOBASE 3.8.2), at the record's scale, less its domestic"
        " trips in CEDS; held for every year"
    )
    rows = [
        (
            WORLD,
            2024,
            "aviation_need_half_income",
            flying.curve.half_income,
            "2011 international dollars a head",
            air_source,
        ),
        (WORLD, 2024, "aviation_need_steepness", flying.curve.steepness, "exponent", air_source),
        (
            WORLD,
            2024,
            "shipping_gdp_elasticity",
            ships.elasticity,
            "growth in freight per growth in world GDP",
            sea_source,
        ),
    ]
    for variable, by_region in shares.items():
        rows += [
            (
                str(region),
                BASE_YEAR,
                variable,
                round(float(share), 4),
                "share of the world's international",
                share_source,
            )
            for region, share in by_region.items()
        ]
    table = pd.DataFrame(rows, columns=["region", "year", "variable", "value", "unit", "source"])
    table = table.assign(step=AVIATION_SHIPPING, status="provisional", kind="background", tier="committed")
    table["licence"] = ["CC BY-SA 4.0" if source == share_source else "CC BY 4.0" for source in table["source"]]
    order = ["step", "region", "year", "variable", "value", "unit", "status", "kind", "tier", "source", "licence"]
    return table[order]


def main() -> None:
    """Fit both, print the tests and write the ledger."""
    ceds = load_ceds(CEDS_RAW, RECORD_YEARS)
    owid = pd.read_csv(OWID_RAW, usecols=["iso_code", "year", "population", "gdp"])
    record = country_record(ceds, owid, (DOMESTIC_FLIGHTS,), SMALLEST_KG_PER_HEAD)
    test = held_out_test(record, EARLY_WINDOWS, HELD_OUT, GRID)
    print(f"Domestic flights, {record.need.shape[1]} countries")
    print_test(test, HELD_OUT)
    ranked = fit_curve(record, WINDOWS, GRID)
    for fitted in ranked[:5]:
        print(f"  {fitted.score:.4f}  {fitted.curve}, fuel falls {fitted.yearly_fall:.2%} a year")

    base, sectors, sector_co2 = load_walk_base(), load_sector_concordance(), load_sector_co2()
    in_table, shares = {}, {}
    for international, (group, variable) in INTERNATIONAL.items():
        in_table[group] = group_co2_gt(base, group, sectors) * MT_PER_GT
        domestic = record_by_region(sector_co2, group).loc[BASE_YEAR]
        abroad = float(record_by_region(sector_co2, international).loc[BASE_YEAR, WORLD])
        shares[variable] = international_shares(in_table[group], domestic, abroad)
        total = domestic.sum() + abroad
        print(
            f"{group}, {BASE_YEAR}: table {in_table[group].sum():.0f} Mt, record {total:.0f}; "
            "shares of the international:"
        )
        print(shares[variable].round(3).to_string())

    drivers = region_drivers(owid)
    flown = in_table[AVIATION] / in_table[AVIATION].sum()
    back = world_backtest(ranked[0], world_series(ceds, ALL_FLIGHTS), drivers, flown, (1990, 2000, 2019))
    print("The world's flights, predicted over actual:", {year: round(ratio, 2) for year, ratio in back.items()})

    gdp = (drivers["income"] * drivers["population"]).sum(axis="columns")
    ships = fit_freight(world_series(ceds, ALL_SHIPS), gdp, SEA_WINDOWS)
    print(f"{SHIPPING}, best first: {[tuple(round(value, 3) for value in pair) for pair in ships[:5]]}")

    curve_error, income_error = test["the curve"].weighted, test["grows with income"].weighted
    air_source = (
        f"Best of a grid on the domestic flights of {record.need.shape[1]} countries, 1980-2019 (error"
        f" {ranked[0].score:.0%}, weighted by CO2, with a fall of {ranked[0].yearly_fall:.1%} a year in fuel;"
        f" {curve_error:.0%} on {HELD_OUT[0]}-{HELD_OUT[1]} when fitted to 2011, where growing with income gives"
        f" {income_error:.0%}). The world's flights of both kinds come out {back[1990]:.2f} and {back[2019]:.2f} of"
        " the record in 1990 and 2019"
    )
    write_with_header(
        ledger_rows(ranked[0], ships[0], shares, air_source),
        AVIATION_SHIPPING_NEED,
        "How flying and freight move with income in the baseline walk after 2023, and how the record's\n"
        "international trips are shared out between regions (redworlds.jobs.aviation_shipping).\n"
        "Flights a head = the region's own 2023 level, times the change since in 1 / (1 + (half_income /\n"
        "income) ** steepness). Freight = the world's GDP to the power shipping_gdp_elasticity.\n"
        "Written by redworlds.jobs.fit_aviation_shipping from CEDS v_2025_03_18 (CC BY 4.0), the Maddison\n"
        "Project Database 2023 (CC BY 4.0), UN population (CC BY 3.0 IGO) and EXIOBASE 3.8.2 (CC BY-SA 4.0).\n"
        "Do not edit by hand; re-run the job.",
    )
    print(f"Wrote {AVIATION_SHIPPING_NEED}")


if __name__ == "__main__":
    main()
