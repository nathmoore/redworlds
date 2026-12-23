"""Tests for the fit of buildings' fuel per head against income (the fitting itself: test_country_need.py)."""

import pandas as pd
import pytest

from redworlds.engine.need import NeedCurve
from redworlds.jobs.country_need import Errors, Fitted
from redworlds.jobs.fit_buildings import CEDS_BUILDINGS, ledger_rows
from redworlds.jobs.fit_road_transport import RECORD_YEARS, country_record
from redworlds.jobs.prepare_sector_co2 import year_columns


def test_the_record_sums_homes_and_services_and_drops_countries_that_burn_almost_nothing() -> None:
    """2 + 4 Mt over 20 million people is 300 kg a head; 0.1 Mt is 5 kg and is left out."""

    def row(country: str, sector: str, kt: float) -> dict:
        return {"country": country, "sector": sector} | dict.fromkeys(year_columns(RECORD_YEARS), kt)

    services, homes = CEDS_BUILDINGS
    ceds = pd.DataFrame([row("ind", services, 2000.0), row("ind", homes, 4000.0), row("eth", homes, 100.0)])
    owid = pd.DataFrame({"iso_code": ["IND", "ETH"], "year": 2011, "population": 2e7, "gdp": 2e11})

    record = country_record(ceds, owid, CEDS_BUILDINGS, smallest_kg_per_head=10.0)

    assert list(record.need.columns) == ["IND"]
    assert record.need.loc[2011, "IND"] == pytest.approx(300.0)


def test_ledger_rows_say_how_the_curve_did_beside_no_change() -> None:
    fitted = Fitted(0.3, NeedCurve(1.0, 8000.0, 1.0), 0.0125)
    test = {"the curve": Errors(0.24, 0.13, 0.15), "per head stays put": Errors(0.29, 0.18, 0.14)}

    rows = ledger_rows(fitted, test).set_index("variable")

    assert rows.loc["buildings_need_half_income", "value"] == 8000.0
    assert rows.loc["buildings_fuel_yearly_fall", "value"] == 0.0125
    assert rows["source"].str.contains("no change per head gives 14%").all()
