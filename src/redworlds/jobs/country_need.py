"""Fit a need per head against income on country histories, and test it on years held out.

Shared by every need the walk takes from income: electricity (``jobs/fit_electricity_demand.py``)
and road fuel (``jobs/fit_road_transport.py``). One curve serves the world (``engine/need.py``).
Each country sits at its own distance from it, and that gap fades. Where the thing measured is
fuel rather than the need itself, a yearly fall says how much less fuel the same need takes.

It fits **changes**, not levels, because the walk uses it that way: a region leaves from its
observed level and moves as its income does. Each candidate of a grid is scored on how well it
carries each country from one year of its record to a later one, larger users counting for more.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from itertools import product
from typing import NamedTuple

import numpy as np
import pandas as pd

from redworlds.engine.need import NeedCurve, need_per_head

Window = tuple[int, int]


@dataclass(frozen=True)
class CountryRecord:
    """A need per head, income per head and population, each by year (down) and country (across)."""

    need: pd.DataFrame
    income: pd.DataFrame
    population: pd.DataFrame


@dataclass(frozen=True)
class CurveGrid:
    """The values tried for each number of the curve."""

    ceilings: tuple[float, ...]
    half_incomes: tuple[float, ...]
    steepnesses: tuple[float, ...]
    fades: tuple[float, ...]
    yearly_falls: tuple[float, ...] = (0.0,)


class Fitted(NamedTuple):
    """One candidate: its mean error over the windows, the curve, and the yearly fall in fuel per need."""

    score: float
    curve: NeedCurve
    yearly_fall: float


class Errors(NamedTuple):
    """How far a prediction is from the record; 0.1 is ten per cent either way."""

    mean: float
    median: float
    weighted: float


def record_from_long(rows: pd.DataFrame) -> CountryRecord:
    """Shape rows of ``iso_code, year, need, income, population`` as a record."""
    wide = {name: rows.pivot(index="year", columns="iso_code", values=name) for name in ("need", "income")}
    return CountryRecord(
        wide["need"], wide["income"], rows.pivot(index="year", columns="iso_code", values="population")
    )


def carried(record: CountryRecord, curve: NeedCurve, start: int, end: int, yearly_fall: float = 0.0) -> pd.Series:
    """Return each country's level per head in ``end`` as the curve carries it from ``start``."""
    gap = record.need.loc[start] / need_per_head(curve, record.income.loc[start])
    at_end = need_per_head(curve, record.income.loc[end]) * gap ** ((1.0 - curve.gap_fade) ** (end - start))
    return at_end * (1.0 - yearly_fall) ** (end - start)


def error(record: CountryRecord, predicted: pd.Series, end: int) -> Errors:
    """Return the error over countries: the mean, the median, and the mean weighted by each country's total."""
    actual = record.need.loc[end]
    known = predicted.notna() & actual.notna()
    ratio = np.exp(np.abs(np.log(predicted[known] / actual[known]))) - 1.0
    totals = (actual * record.population.loc[end])[known]
    return Errors(float(ratio.mean()), float(ratio.median()), float(np.average(ratio, weights=totals)))


def fit_curve(record: CountryRecord, windows: Sequence[Window], grid: CurveGrid) -> list[Fitted]:
    """Return every candidate with its mean weighted error over the windows, best first."""
    scored = []
    for ceiling, half_income, steepness, fade, fall in product(
        grid.ceilings, grid.half_incomes, grid.steepnesses, grid.fades, grid.yearly_falls
    ):
        curve = NeedCurve(ceiling, half_income, steepness, fade)
        errors = [error(record, carried(record, curve, start, end, fall), end).weighted for start, end in windows]
        scored.append(Fitted(float(np.mean(errors)), curve, fall))
    return sorted(scored, key=lambda fitted: fitted.score)


def simple_rules(record: CountryRecord, start: int, end: int, trend_from: int = 2000) -> dict[str, pd.Series]:
    """Return what three simpler rules say each country's level per head is in ``end``."""
    need, income = record.need, record.income
    growth = income.loc[end] / income.loc[start]
    trend = (need.loc[start] / income.loc[start]) / (need.loc[trend_from] / income.loc[trend_from])
    return {
        "per head stays put": need.loc[start],
        "grows with income": need.loc[start] * growth,
        f"trend in use per unit of GDP, {trend_from}-{start}, carried on": need.loc[start]
        * growth
        * trend ** ((end - start) / (start - trend_from)),
    }


def held_out_test(
    record: CountryRecord, windows: Sequence[Window], held_out: Window, grid: CurveGrid
) -> dict[str, Errors]:
    """Return {rule: errors} over the held-out window: the curve fitted on ``windows``, and the simpler rules."""
    start, end = held_out
    early = fit_curve(record, windows, grid)[0]
    results = {"the curve": error(record, carried(record, early.curve, start, end, early.yearly_fall), end)}
    return results | {name: error(record, need, end) for name, need in simple_rules(record, start, end).items()}


def print_test(results: dict[str, Errors], held_out: Window) -> None:
    """Print the held-out test."""
    print(f"Held out: {held_out[1]} from {held_out[0]}. Error by country (mean; median) and weighted by size")
    for name, errors in results.items():
        print(f"  {name}: {errors.mean:.0%}; {errors.median:.0%}; weighted {errors.weighted:.0%}")
