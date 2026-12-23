"""Tests for the fit of industry's fuel (the curve fitting itself: test_country_need.py)."""

from redworlds.engine.need import NeedCurve
from redworlds.jobs.country_need import Errors, Fitted
from redworlds.jobs.fit_other_fuel import MADE_BY_TONNES, ledger_rows, sectors_of
from redworlds.jobs.prepare_sector_co2 import INDUSTRY_FUEL, INDUSTRY_PROCESSES, load_ceds_concordance


def test_industry_is_fitted_without_steel_and_cement() -> None:
    sectors = sectors_of((INDUSTRY_FUEL, INDUSTRY_PROCESSES), load_ceds_concordance())

    assert "1A2c_Ind-Comb-Chemicals" in sectors
    assert not set(sectors) & set(MADE_BY_TONNES)
    assert set(MADE_BY_TONNES) <= set(load_ceds_concordance())


def test_ledger_rows_halve_the_yearly_fall_after_2050() -> None:
    errors = Errors(0.3, 0.2, 0.34)
    rows = ledger_rows(
        Fitted(0.33, NeedCurve(1.0, 40000.0, 1.0), 0.02), {"the curve": errors, "per head stays put": errors}
    )

    rates = rows[rows["variable"] == "industry_fuel_rate"].set_index("year")["value"]
    assert rates.to_dict() == {2023: -0.02, 2050: -0.01}
    assert rows.set_index("variable").loc["industry_need_half_income", "value"] == 40000.0
