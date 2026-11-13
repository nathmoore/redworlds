"""Tests for technology maturity arithmetic (src/redworlds/engine/technology.py).

Plain numbers in, plain numbers out: none of these needs an input-output table.
"""

import pytest

from redworlds.engine.technology import (
    capacity_added,
    capital_recovery_factor,
    cost_per_doubling,
    experience_curve_cost,
    experience_exponent,
    fleet_capital_consumption,
    fleet_recipe,
)


def test_experience_exponent_recovers_a_known_learning_rate() -> None:
    """Cost falling 20% over one doubling is an exponent of about 0.32."""
    exponent = experience_exponent(cost_then=100.0, cost_now=80.0, built_then=10.0, built_now=20.0)

    assert exponent == pytest.approx(0.3219, abs=1e-4)
    assert cost_per_doubling(exponent) == pytest.approx(0.20)


def test_experience_exponent_needs_growth() -> None:
    """Without more having been built there is no curve to fit."""
    with pytest.raises(ValueError, match="must have grown"):
        experience_exponent(100.0, 80.0, 10.0, 10.0)


def test_experience_curve_passes_through_its_anchor_and_halves_as_fitted() -> None:
    """The curve returns the anchor cost at the anchor, and the fitted fall per doubling."""
    exponent = experience_exponent(100.0, 80.0, 10.0, 20.0)

    assert experience_curve_cost(20.0, 20.0, 80.0, exponent) == pytest.approx(80.0)
    assert experience_curve_cost(10.0, 20.0, 80.0, exponent) == pytest.approx(100.0)
    assert experience_curve_cost(40.0, 20.0, 80.0, exponent) == pytest.approx(64.0)


def test_capacity_added_counts_the_first_year_whole_and_ignores_falls() -> None:
    """The first year's capacity is all new; a fall in capacity is not negative building."""
    added = capacity_added({2000: 5.0, 2001: 8.0, 2002: 7.0, 2003: 10.0})

    assert added == {2000: 5.0, 2001: 3.0, 2002: 0.0, 2003: 3.0}


def test_fleet_capital_consumption_is_a_life_share_of_each_units_cost() -> None:
    """Each unit in service is charged cost over life; the build year counts for half."""
    added = {2000: 10.0, 2005: 20.0, 2010: 40.0}
    cost = {2000: 9.0, 2005: 6.0, 2010: 3.0}

    consumed = fleet_capital_consumption(added, cost, year=2010, life_years=10)

    # 2000 has retired (it served 2000 to 2009); 2005 counts in full; 2010 for half a year.
    assert consumed == pytest.approx((20.0 * 6.0 + 0.5 * 40.0 * 3.0) / 10)


def test_capital_recovery_factor_at_zero_interest_is_straight_line() -> None:
    """With no return required the yearly payment is cost over life; any return raises it."""
    assert capital_recovery_factor(0.0, 25) == pytest.approx(1 / 25)
    assert capital_recovery_factor(0.05, 25) == pytest.approx(0.07095, abs=1e-5)


def test_fleet_recipe_splits_costs_and_prices_in_the_return() -> None:
    """Purchases follow the splits; the price adds unbought running cost and the return."""
    recipe = fleet_recipe(
        capital_consumed=100.0,
        running_cost=20.0,
        generation=10.0,
        capital_split={"machinery": 0.75, "construction": 0.25},
        running_split={"services": 0.5},
        life_years=25,
        cost_of_capital=0.0,
    )

    assert recipe.inputs == {
        "machinery": pytest.approx(7.5),
        "construction": pytest.approx(2.5),
        "services": pytest.approx(1.0),
    }
    # No return on capital at a zero rate, so the price is all costs over generation.
    assert recipe.price == pytest.approx(12.0)

    with_return = fleet_recipe(100.0, 20.0, 10.0, {"machinery": 1.0}, {}, 25, 0.05)
    assert with_return.price == pytest.approx((100.0 * 0.07095 * 25 + 20.0) / 10.0, rel=1e-3)
    assert sum(with_return.inputs.values()) < with_return.price


def test_fleet_recipe_rejects_bad_splits_and_no_generation() -> None:
    """A capital split must be whole, a running split at most whole, and output positive."""
    with pytest.raises(ValueError, match="capital_split"):
        fleet_recipe(100.0, 20.0, 10.0, {"machinery": 0.9}, {}, 25, 0.05)
    with pytest.raises(ValueError, match="running_split"):
        fleet_recipe(100.0, 20.0, 10.0, {"machinery": 1.0}, {"services": 1.2}, 25, 0.05)
    with pytest.raises(ValueError, match="positive generation"):
        fleet_recipe(100.0, 20.0, 0.0, {"machinery": 1.0}, {}, 25, 0.05)
