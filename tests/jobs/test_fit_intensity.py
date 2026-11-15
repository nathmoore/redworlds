"""Tests for the crude intensity step's fit and forward rule (src/redworlds/jobs/fit_intensity.py).

The fit itself needs the cached world, so these tests cover the rate arithmetic, the
treatment of cells that cannot be fitted, the ledger the job writes and the factors it
gives across the four periods, and the shape of the committed ledger.
"""

import pandas as pd
import pytest

from redworlds.engine.emission_rates import group_factors
from redworlds.jobs.fit_intensity import (
    FITTED_GROUPS,
    IEA_RATE_2035_TO_2050,
    IEA_RATE_TO_2035,
    RATE_AFTER_2050,
    fit_rates,
    fitted_rate,
    rate_rows,
    unfit_reason,
)
from redworlds.jobs.sector_groups import END_USE, INDUSTRY, POWER, load_intensity_rates

LEDGER_COLUMNS = ["step", "region", "year", "variable", "value", "unit", "status", "kind", "tier", "source", "licence"]


def test_fitted_rate_turns_the_models_change_into_the_records() -> None:
    """Model doubles over eight years, record is flat: the rate halves output's CO2 over the eight."""
    rate = fitted_rate(1.0, 1.0, 2.0, 4.0, years=8)

    assert (1.0 + rate) ** 8 == pytest.approx(0.5)
    assert fitted_rate(1.0, 1.5, 2.0, 3.0, years=8) == pytest.approx(0.0)


def test_unfit_reason_names_tiny_groups_and_implausible_rates() -> None:
    """Under 5 Mt on either side, or beyond 10% a year, is not a meaningful fit."""
    assert unfit_reason(1.0, 1.0, 2.0, 2.2, years=8) == ""
    assert "Mt" in unfit_reason(0.001, 0.002, 1.0, 1.0, years=8)
    assert "a year" in unfit_reason(1.0, 0.1, 1.0, 1.0, years=8)


def test_fit_rates_gives_an_unfittable_cell_its_groups_world_rate() -> None:
    """The tiny cell takes the rate fitted on both regions summed, and says so."""
    index = pd.MultiIndex.from_tuples([("North", INDUSTRY), ("South", INDUSTRY), ("North", POWER)])
    observed = pd.DataFrame({2011: [1.0, 0.001, 5.0], 2019: [1.0, 0.002, 5.0]}, index=index)
    model_start = pd.Series([1.0, 0.001, 5.0], index=index)
    model_end = pd.Series([2.0, 0.002, 6.0], index=index)

    fitted = fit_rates(model_start, model_end, observed, groups=(INDUSTRY,)).set_index(["region", "group"])

    assert len(fitted) == 2
    assert fitted.loc[("North", INDUSTRY), "note"] == ""
    world = fitted_rate(1.001, 1.002, 1.001, 2.002, years=8)
    assert fitted.loc[("South", INDUSTRY), "rate"] == pytest.approx(world)
    assert "world rate" in fitted.loc[("South", INDUSTRY), "note"]


def _rates(fitted_rate_value: float = -0.02) -> pd.DataFrame:
    fitted = pd.DataFrame(
        [
            {"region": "North", "group": INDUSTRY, "rate": fitted_rate_value, "note": ""},
            {"region": "North", "group": END_USE, "rate": 0.01, "note": ""},
        ]
    )
    return rate_rows(fitted)


def test_rate_rows_have_the_ledger_columns_and_four_periods_per_cell() -> None:
    """One row per region, group and period, the fitted one committed and the published ones read off."""
    rates = _rates()

    assert list(rates.columns) == LEDGER_COLUMNS
    assert len(rates) == 2 * 4
    industry = rates[rates["variable"] == INDUSTRY].set_index("year")
    assert list(industry.index) == [2011, 2025, 2035, 2050]
    assert industry["tier"].tolist() == ["committed", "read off", "read off", "read off"]
    assert set(rates["status"]) == {"placeholder"}
    assert industry.loc[2050, "value"] == pytest.approx(IEA_RATE_2035_TO_2050 / 2.0)


@pytest.mark.parametrize(
    ("year", "expected"),
    [
        (2011, 1.0),
        (2019, 0.98**8),
        (2025, 0.98**14),
        (2035, 0.98**14 * (1 + IEA_RATE_TO_2035) ** 10),
        (2050, 0.98**14 * (1 + IEA_RATE_TO_2035) ** 10 * (1 + IEA_RATE_2035_TO_2050) ** 15),
        (
            2100,
            0.98**14 * (1 + IEA_RATE_TO_2035) ** 10 * (1 + IEA_RATE_2035_TO_2050) ** 15 * (1 + RATE_AFTER_2050) ** 50,
        ),
    ],
)
def test_the_ledger_gives_each_periods_rate_over_its_years(year: int, expected: float) -> None:
    """A fitted -2% a year carries to 2025; the IEA's rates and the half rate follow."""
    assert group_factors(_rates(), year)[("North", INDUSTRY)] == pytest.approx(expected)


def test_committed_ledger_covers_every_region_and_fitted_group() -> None:
    """Seven regions, the fitted groups, four periods each; no power and heat."""
    rates = load_intensity_rates()

    assert list(rates.columns) == LEDGER_COLUMNS
    assert len(rates) == 7 * len(FITTED_GROUPS) * 4
    assert set(rates["variable"]) == set(FITTED_GROUPS)
    assert POWER not in set(rates["variable"])
    assert rates["value"].abs().max() <= 0.10
