"""Tests for scoring (src/redworlds/engine/scoring.py).

Everything here runs on pymrio's built-in test world, so no EXIOBASE download is needed.
That world's satellite account is ``emissions`` with two-level stressor rows, so the
tests pass the extension and stressor explicitly rather than relying on the
EXIOBASE-specific defaults.
"""

import pytest

from redworlds.engine.io_tables import recalculate_from_final_demand, scale_final_demand
from redworlds.engine.scoring import (
    WINDOW_END,
    WINDOW_START,
    annual_delta,
    build_deployment_curves,
    change_over_window,
    combine_jcurves,
    cumulative_delta,
    deployment_curve,
    gdp_impact,
)

TEST_EXTENSION = "emissions"
TEST_STRESSOR = ("emission_type1", "air")
WINDOW_LENGTH = WINDOW_END - WINDOW_START + 1


@pytest.fixture
def halved_food_mrio(test_mrio):
    """The test world with reg1's final demand for food halved, recalculated."""
    cut = scale_final_demand(test_mrio, "reg1", "food", 0.5)
    return recalculate_from_final_demand(cut)


def test_the_window_runs_from_the_opening_year_to_2100() -> None:
    """The scoring window is the game's: it opens in 2040 (Nathan, 2026-12-24) and counts to 2100."""
    assert (WINDOW_START, WINDOW_END) == (2040, 2100)


def test_annual_delta_of_identical_systems_is_zero(test_mrio) -> None:
    """A world compared with itself has moved no carbon."""
    assert annual_delta(test_mrio, test_mrio, TEST_EXTENSION, TEST_STRESSOR) == 0.0


def test_annual_delta_is_negative_when_demand_is_cut(test_mrio, halved_food_mrio) -> None:
    """Cutting final demand abates, so the delta is negative."""
    delta = annual_delta(test_mrio, halved_food_mrio, TEST_EXTENSION, TEST_STRESSOR)
    assert delta < 0.0


def test_annual_delta_is_antisymmetric(test_mrio, halved_food_mrio) -> None:
    """Swapping baseline and shocked flips the sign: the delta is a plain difference."""
    abated = annual_delta(test_mrio, halved_food_mrio, TEST_EXTENSION, TEST_STRESSOR)
    reversed_delta = annual_delta(halved_food_mrio, test_mrio, TEST_EXTENSION, TEST_STRESSOR)
    assert reversed_delta == pytest.approx(-abated)


def test_cumulative_delta_flat_curve(test_mrio, halved_food_mrio) -> None:
    """A fully deployed intervention repeats its annual delta in every year of the window."""
    delta = annual_delta(test_mrio, halved_food_mrio, TEST_EXTENSION, TEST_STRESSOR)
    result = cumulative_delta(delta, [1.0] * WINDOW_LENGTH)

    assert result["co2_delta_cumulative"] == pytest.approx(WINDOW_LENGTH * delta)
    assert [point["year"] for point in result["jcurve"]] == list(range(2040, 2101, 5))
    assert len(result["jcurve"]) == 13
    assert all(point["value"] == pytest.approx(delta) for point in result["jcurve"])


def test_cumulative_delta_zero_curve_scores_nothing() -> None:
    """A tape that never deploys scores zero, whatever its full-deployment delta."""
    result = cumulative_delta(-1.0e9, [0.0] * WINDOW_LENGTH)

    assert result["co2_delta_cumulative"] == 0.0
    assert all(point["value"] == 0.0 for point in result["jcurve"])


def test_cumulative_delta_rejects_wrong_curve_length() -> None:
    """A curve that does not cover the window is a caller bug, not something to pad."""
    with pytest.raises(ValueError, match="one multiplier per year"):
        cumulative_delta(-1.0e9, [1.0] * 50)


def test_cumulative_delta_build_is_two_phases_summed() -> None:
    """A BUILD tape emits while it is built, then abates: the summed J-curve starts above zero.

    Construction and operation are separate shocks with their own annual deltas, so BUILD
    scores each through its own 0-to-1 curve and adds the results.
    """
    construction_years = 10
    building = [1.0] * construction_years + [0.0] * (WINDOW_LENGTH - construction_years)
    operating = [0.0] * construction_years + [1.0] * (WINDOW_LENGTH - construction_years)
    hump = cumulative_delta(+2.0e8, building)  # capex emits
    displacement = cumulative_delta(-1.0e9, operating)  # new plant abates

    total = hump["co2_delta_cumulative"] + displacement["co2_delta_cumulative"]
    jcurve = [
        {"year": h["year"], "value": h["value"] + d["value"]}
        for h, d in zip(hump["jcurve"], displacement["jcurve"], strict=True)
    ]
    assert (jcurve[0]["year"], jcurve[-1]["year"]) == (2040, 2100)
    assert jcurve[0]["value"] > 0.0
    assert jcurve[-1]["value"] < 0.0
    assert total == pytest.approx(10 * 2.0e8 - 51 * 1.0e9)


def test_default_deployment_curve_matches_documented_fraction() -> None:
    curve = deployment_curve()
    assert curve[:3] == pytest.approx((0.1, 0.2, 0.3))
    assert curve[-1] == 1.0
    assert sum(curve) / WINDOW_LENGTH == pytest.approx(0.926, abs=0.0005)


@pytest.mark.parametrize("build_years, expected", [(10, 0.803), (20, 0.639)])
def test_build_operating_curve_matches_documented_fraction(build_years: int, expected: float) -> None:
    construction, operating = build_deployment_curves(build_years)
    assert sum(construction) == build_years
    assert operating[:build_years] == (0.0,) * build_years
    assert operating[build_years : build_years + 5] == pytest.approx((0.2, 0.4, 0.6, 0.8, 1.0))
    assert sum(operating) / WINDOW_LENGTH == pytest.approx(expected, abs=0.0005)


def test_curves_cover_a_window_that_opens_in_2050() -> None:
    """The opening year is a parameter: 2050 to 2100 is 51 years, with the same ramps at its start."""
    curve = deployment_curve(start_year=2050)
    construction, operating = build_deployment_curves(10, start_year=2050)

    assert len(curve) == len(construction) == len(operating) == 51
    assert curve[:3] == pytest.approx((0.1, 0.2, 0.3))
    assert sum(construction) == 10
    assert operating[9:12] == pytest.approx((0.0, 0.2, 0.4))
    assert [point["year"] for point in cumulative_delta(-1.0, curve, 2050)["jcurve"]] == list(range(2050, 2101, 5))


def test_change_over_window_is_straight_between_solved_years() -> None:
    """The multiplier is 1 at the opening, right at each solved year, and on a line between them."""
    change = change_over_window({2050: -20.0, 2060: -10.0, 2100: -5.0})

    assert len(change) == 51
    assert change[0] == 1.0
    assert change[5] == pytest.approx(0.75)
    assert change[10] == pytest.approx(0.5)
    assert change[30] == pytest.approx(0.375)
    assert change[-1] == pytest.approx(0.25)


def test_change_over_window_holds_one_solve_and_follows_a_changed_sign() -> None:
    assert set(change_over_window({2050: -20.0})) == {1.0}
    assert change_over_window({2050: -20.0, 2100: 10.0})[-1] == pytest.approx(-0.5)


def test_change_over_window_needs_an_opening_effect() -> None:
    with pytest.raises(ValueError, match="no effect in the opening year"):
        change_over_window({2050: 0.0, 2100: -1.0})


def test_combine_jcurves_adds_aligned_values() -> None:
    left = [{"year": 2050, "value": 2.0}, {"year": 2055, "value": 3.0}]
    right = [{"year": 2050, "value": -1.0}, {"year": 2055, "value": -4.0}]
    assert combine_jcurves(left, right) == [{"year": 2050, "value": 1.0}, {"year": 2055, "value": -1.0}]


def test_gdp_impact_of_identical_systems_is_zero(test_mrio) -> None:
    """No shock, no booked contraction."""
    assert gdp_impact(test_mrio, test_mrio) == 0.0


def test_gdp_impact_books_the_spend_that_left_the_model(test_mrio, halved_food_mrio) -> None:
    """Under RE2 the removed final demand is exactly the GDP reduction booked."""
    # Halving reg1's food demand removes half of that block of the original Y.
    food_bought_by_reg1 = test_mrio.Y.loc[(slice(None), "food"), ("reg1", slice(None))].to_numpy().sum()

    impact = gdp_impact(test_mrio, halved_food_mrio)

    assert impact < 0.0
    assert impact == pytest.approx(-0.5 * float(food_bought_by_reg1))
