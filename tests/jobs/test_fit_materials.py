"""Tests for the materials fit (src/redworlds/jobs/fit_materials.py), on made-up countries."""

import numpy as np
import pandas as pd
import pytest

from redworlds.engine.materials import StockCurve, flat_build_speed, production_path
from redworlds.jobs.fit_materials import (
    History,
    fit_speed,
    gap_left,
    rule_per_head,
    stock_before,
    yearly_fade,
)
from redworlds.jobs.ledger import load_ledger_table
from redworlds.jobs.materials import MATERIALS_LEDGER

CURVE = StockCurve(ceiling=35.0, half_income=8000.0, steepness=2.5, lifetime=70.0)


def _country(speed: float, extra: float = 0.0) -> History:
    """A country that follows the rule exactly from 1960 at one speed, plus a fixed amount per head."""
    years = np.arange(1960, 2020)
    drivers = pd.DataFrame({"income": 1500.0 * 1.04 ** (years - 1960), "population": 50.0}, index=years)
    made = production_path(drivers, CURVE, flat_build_speed(speed, drivers), stock=0.0) + extra * 50.0
    return History(years, made.to_numpy(), drivers["population"].to_numpy(), drivers["income"].to_numpy())


@pytest.mark.parametrize("speed", [0.01, 0.045, 0.12])
def test_the_fit_finds_the_speed_a_country_was_built_with(speed: float) -> None:
    fit = fit_speed(_country(speed), CURVE, (1960, 2019))
    assert fit.speed == pytest.approx(speed, rel=0.05)
    assert fit.error < 0.03


def test_the_fits_rule_is_the_engines_rule() -> None:
    country = _country(0.03)
    path = rule_per_head(country, CURVE, np.array([0.03]), (1960, 2019))[:, 0]
    assert path == pytest.approx(country.made / country.people)


def test_stock_before_counts_only_earlier_years() -> None:
    record = History(np.array([2000, 2001, 2002]), np.array([10.0, 10.0, 99.0]), np.ones(3), np.ones(3))
    assert stock_before(record, 2000, 10.0) == 0.0
    assert stock_before(record, 2002, 10.0) == pytest.approx(19.0)


def test_a_country_on_the_rule_has_no_gap_and_a_fade_is_a_yearly_share() -> None:
    assert yearly_fade(1.0) == 0.0
    assert yearly_fade(-0.3) == 1.0  # overshot: gone within the ten years
    assert (1.0 - yearly_fade(0.2)) ** 10 == pytest.approx(0.2)
    assert gap_left(_country(0.03), CURVE, 0.02) > 0.0


def test_committed_parameters_have_the_ledgers_shape_and_a_speed_for_every_region() -> None:
    table = load_ledger_table(MATERIALS_LEDGER)
    for material in ("cement", "steel"):
        speeds = table[table["variable"] == f"{material}_build_speed"]
        assert len(speeds) == 7
        assert speeds["value"].between(0.002, 0.5, inclusive="neither").all()  # inside the speeds tried
