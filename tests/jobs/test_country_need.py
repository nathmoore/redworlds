"""Tests for fitting a need per head against income, on a made-up set of countries."""

import numpy as np
import pandas as pd
import pytest

from redworlds.engine.need import NeedCurve, need_per_head
from redworlds.jobs.country_need import CountryRecord, CurveGrid, carried, error, fit_curve, held_out_test, simple_rules

TRUE = NeedCurve(ceiling=8000.0, half_income=20000.0, steepness=1.75, gap_fade=0.0)
YEARS = [1990, 1995, 2000, 2005, 2011, 2022]
EARLY = ((1990, 2000), (2000, 2011))
GRID = CurveGrid((6000.0, 8000.0), (12000.0, 20000.0), (1.0, 1.75), (0.0, 0.02), (0.0, 0.01))


def made_up_record() -> CountryRecord:
    """Three countries on the curve exactly, one of them always 1.5 times above it."""
    income = pd.DataFrame(
        {
            "AAA": np.linspace(2000, 12000, 6),
            "BBB": np.linspace(10000, 30000, 6),
            "CCC": np.linspace(30000, 60000, 6),
        },
        index=YEARS,
    )
    need = income.apply(lambda column: need_per_head(TRUE, column)) * pd.Series({"AAA": 1.0, "BBB": 1.5, "CCC": 1.0})
    return CountryRecord(need, income, pd.DataFrame(5e7, index=YEARS, columns=income.columns))


def test_the_true_curve_carries_every_country_without_error() -> None:
    record = made_up_record()

    assert error(record, carried(record, TRUE, 1990, 2022), 2022) == pytest.approx((0.0, 0.0, 0.0), abs=1e-9)


def test_a_curve_beats_the_simpler_rules_where_use_levels_off() -> None:
    record = made_up_record()

    results = held_out_test(record, EARLY, (2011, 2022), GRID)
    curve, *others = results.values()

    assert len(others) == 3
    assert all(curve.mean < other.mean for other in others)


def test_simple_rules_are_what_they_say() -> None:
    record = made_up_record()
    need, income = record.need["CCC"], record.income["CCC"]

    rules = simple_rules(record, 2011, 2022)

    assert rules["per head stays put"]["CCC"] == pytest.approx(need[2011])
    assert rules["grows with income"]["CCC"] == pytest.approx(need[2011] * income[2022] / income[2011])


def test_the_fit_finds_the_curve_and_the_yearly_fall_in_fuel() -> None:
    """Where the record is fuel, and the same need takes 1% less of it each year, the fit tells the two apart."""
    record = made_up_record()
    falling = pd.Series({year: 0.99 ** (year - 1990) for year in YEARS})
    fuel = CountryRecord(record.need.mul(falling, axis="index"), record.income, record.population)

    best = fit_curve(fuel, EARLY, GRID)[0]

    # A curve that only carries changes, with no fading gap, cannot tell one ceiling from another.
    assert (best.curve.half_income, best.curve.steepness, best.curve.gap_fade) == (20000.0, 1.75, 0.0)
    assert best.yearly_fall == 0.01
    assert best.score == pytest.approx(0.0, abs=1e-9)
