"""Tests for the fit of electricity per head against income (the fitting itself: test_country_need.py)."""

import pandas as pd
import pytest

from redworlds.engine.need import NeedCurve
from redworlds.jobs.country_need import Errors, Fitted
from redworlds.jobs.fit_electricity_demand import country_record, ledger_rows

TRUE = NeedCurve(ceiling=8000.0, half_income=20000.0, steepness=1.75, gap_fade=0.0)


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

    assert list(record.need.columns) == ["AAA"]
    assert record.need.loc[2011, "AAA"] == pytest.approx(2500.0)
    assert record.income.loc[2011, "AAA"] == pytest.approx(10000.0)


def test_ledger_rows_hold_the_curve() -> None:
    rows = ledger_rows(Fitted(0.17, TRUE, 0.0), {"curve": Errors(0.3, 0.2, 0.13)}).set_index("variable")

    assert rows.loc["demand_ceiling", "value"] == 8000.0
    assert rows.loc["demand_gap_fade", "value"] == 0.0
    assert (rows["licence"] == "CC BY 4.0").all()
