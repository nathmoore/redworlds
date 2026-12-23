"""Tests for the fit of road fuel per head against income (the fitting itself: test_country_need.py)."""

import pandas as pd
import pytest

from redworlds.engine.need import NeedCurve
from redworlds.jobs.country_need import Errors, Fitted
from redworlds.jobs.fit_road_transport import RECORD_YEARS, country_record, ledger_rows
from redworlds.jobs.prepare_sector_co2 import year_columns


def test_country_record_is_road_co2_per_head_of_large_countries() -> None:
    """20 Mt over 20 million people is a tonne each; other sectors and small countries are dropped."""
    columns = {column: 20000.0 for column in year_columns(RECORD_YEARS)}
    ceds = pd.DataFrame(
        [
            {"country": "ind", "sector": "1A3b_Road"} | columns,
            {"country": "ind", "sector": "1A3c_Rail"} | columns,
            {"country": "isl", "sector": "1A3b_Road"} | columns,
        ]
    )
    owid = pd.DataFrame(
        {"iso_code": ["IND", "ISL"], "year": [2011, 2011], "population": [2e7, 4e5], "gdp": [2e11, 1e10]}
    )

    record = country_record(ceds, owid)

    assert list(record.need.columns) == ["IND"]
    assert record.need.loc[2011, "IND"] == pytest.approx(1000.0)
    assert record.income.loc[2011, "IND"] == pytest.approx(10000.0)


def test_ledger_rows_hold_the_curve_and_the_fall_in_fuel() -> None:
    fitted = Fitted(0.16, NeedCurve(4000.0, 40000.0, 1.0, 0.01), 0.0025)

    rows = ledger_rows(fitted, {"the curve": Errors(0.2, 0.1, 0.11)}).set_index("variable")

    assert rows.loc["road_need_ceiling", "value"] == 4000.0
    assert rows.loc["road_fuel_yearly_fall", "value"] == 0.0025
    assert rows["source"].str.contains("11% on 2011-2019").all()
