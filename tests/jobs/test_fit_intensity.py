"""Tests for the crude intensity step's fit and forward rule (src/redworlds/jobs/fit_intensity.py).

The fit itself needs the cached world, so these tests cover the rate arithmetic, the
treatment of cells that cannot be fitted, the ledger the job writes and the factors it
gives across the periods, and the shape of the committed ledger.
"""

import pandas as pd
import pytest

from redworlds.engine.emission_rates import group_factors
from redworlds.jobs.fit_intensity import (
    RATE_GROUPS,
    TONNE_RATE_AFTER_2050,
    TONNE_RATE_AHEAD,
    fit_rates,
    fitted_rate,
    rate_rows,
    tonne_rates,
    unfit_reason,
)
from redworlds.jobs.prepare_sector_co2 import FUEL_SUPPLY
from redworlds.jobs.sector_groups import (
    CEMENT_RATE,
    INDUSTRY,
    POWER,
    STEEL_RATE,
    load_intensity_rates,
)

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


def test_tonne_rates_are_the_worlds_change_in_co2_per_tonne() -> None:
    history = pd.DataFrame(
        {
            "region": ["North", "South"] * 2,
            "year": [2011, 2011, 2019, 2019],
            "steel": [1.0, 1.0, 2.0, 2.0],
            "steel_co2": [2.0, 2.0, 4.0, 4.0 * 0.99**8 * 2 - 4.0],
            "cement": [1.0, 1.0, 1.0, 1.0],
            "minerals_fuel_co2": [0.3, 0.3, 0.3, 0.3],
        }
    )
    rates = tonne_rates(history)
    assert rates[STEEL_RATE] == pytest.approx(-0.01)
    assert rates[CEMENT_RATE] == pytest.approx(0.0)


def _rates(measured: float = -0.02) -> pd.DataFrame:
    fitted = pd.DataFrame(
        [
            {"region": "North", "group": STEEL_RATE, "rate": measured, "note": "measured"},
            {"region": "North", "group": FUEL_SUPPLY, "rate": 0.01, "note": ""},
        ]
    )
    return rate_rows(fitted)


def test_rate_rows_have_the_ledger_columns_and_a_period_for_each_change_of_rate() -> None:
    """Steel has three periods; fuel supply has two, and nothing changes after the fit."""
    rates = _rates()

    assert list(rates.columns) == LEDGER_COLUMNS
    steel = rates[rates["variable"] == STEEL_RATE].set_index("year")
    assert steel["value"].to_dict() == {2011: -0.02, 2025: TONNE_RATE_AHEAD, 2050: TONNE_RATE_AFTER_2050}
    assert steel["tier"].tolist() == ["committed", "read off", "read off"]
    fuel = rates[rates["variable"] == FUEL_SUPPLY].set_index("year")
    assert fuel["value"].to_dict() == {2011: 0.01, 2025: 0.0}
    assert set(rates["status"]) == {"placeholder"}


@pytest.mark.parametrize(
    ("year", "steel", "fuel"),
    [
        (2011, 1.0, 1.0),
        (2019, 0.98**8, 1.01**8),
        (2050, 0.98**14 * (1 + TONNE_RATE_AHEAD) ** 25, 1.01**14),
        (2100, 0.98**14 * (1 + TONNE_RATE_AHEAD) ** 25 * (1 + TONNE_RATE_AFTER_2050) ** 50, 1.01**14),
    ],
)
def test_the_ledger_gives_each_periods_rate_over_its_years(year: int, steel: float, fuel: float) -> None:
    """The rate to 2025, the one after it, and half of that after 2050."""
    factors = group_factors(_rates(), year)

    assert factors[("North", STEEL_RATE)] == pytest.approx(steel)
    assert factors[("North", FUEL_SUPPLY)] == pytest.approx(fuel)


def test_committed_ledger_covers_every_region_and_group_the_step_sets() -> None:
    """Seven regions; fuel supply with two periods, steel and cement's fuel with three each."""
    rates = load_intensity_rates()

    assert list(rates.columns) == LEDGER_COLUMNS
    assert len(rates) == 7 * (2 + 3 + 3)
    assert set(rates["variable"]) == set(RATE_GROUPS)
    assert rates["value"].abs().max() <= 0.10
