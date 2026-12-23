"""Tests for the fit of electricity per head against income, on a made-up set of countries."""

import numpy as np
import pandas as pd
import pytest

from redworlds.engine.need import NeedCurve, need_per_head
from redworlds.jobs.fit_electricity_demand import (
    CountryRecord,
    carried,
    country_record,
    error,
    held_out_test,
    ledger_rows,
    simple_rules,
)

TRUE = NeedCurve(ceiling=8000.0, half_income=20000.0, steepness=1.75, gap_fade=0.0)
YEARS = [1990, 1995, 2000, 2005, 2011, 2022]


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
    kwh = income.apply(lambda column: need_per_head(TRUE, column)) * pd.Series({"AAA": 1.0, "BBB": 1.5, "CCC": 1.0})
    return CountryRecord(kwh, income, pd.DataFrame(5e7, index=YEARS, columns=income.columns))


def test_the_true_curve_carries_every_country_without_error() -> None:
    record = made_up_record()

    assert error(record, carried(record, TRUE, 1990, 2022), 2022) == pytest.approx((0.0, 0.0), abs=1e-9)


def test_a_curve_beats_the_simpler_rules_where_use_levels_off() -> None:
    record = made_up_record()

    results = held_out_test(record)
    curve, *others = results.values()

    assert len(others) == 3
    assert all(curve[0] < other[0] for other in others)


def test_simple_rules_are_what_they_say() -> None:
    record = made_up_record()
    kwh, income = record.kwh["CCC"], record.income["CCC"]

    rules = simple_rules(record, 2011, 2022)

    assert rules["per head stays put"]["CCC"] == pytest.approx(kwh[2011])
    assert rules["grows with income"]["CCC"] == pytest.approx(kwh[2011] * income[2022] / income[2011])


def test_country_record_joins_the_two_files_and_drops_small_countries() -> None:
    ember = pd.DataFrame(
        {
            "ISO 3 code": ["AAA", "SML", None],
            "Year": [2011, 2011, 2011],
            "Electricity source": ["Total generation"] * 3,
            "Generation (TWh)": [50.0, 1.0, 999.0],
        }
    )
    owid = pd.DataFrame({"iso_code": ["AAA", "SML"], "year": 2011, "population": [2e7, 1e6], "gdp": [2e11, 1e10]})

    record = country_record(ember, owid)

    assert list(record.kwh.columns) == ["AAA"]
    assert record.kwh.loc[2011, "AAA"] == pytest.approx(2500.0)
    assert record.income.loc[2011, "AAA"] == pytest.approx(10000.0)


def test_ledger_rows_hold_the_curve() -> None:
    rows = ledger_rows(TRUE, 0.17, {"curve": (0.3, 0.13)}).set_index("variable")

    assert rows.loc["demand_ceiling", "value"] == 8000.0
    assert rows.loc["demand_gap_fade", "value"] == 0.0
    assert (rows["licence"] == "CC BY 4.0").all()
