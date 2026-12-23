"""Tests for the emission-rate step (src/redworlds/engine/emission_rates.py), on pymrio's test world."""

from typing import Any

import pandas as pd
import pymrio
import pytest

from redworlds.engine.emission_rates import (
    apply_intensity,
    cumulative_factor,
    group_factors,
    intensity_factors,
    scale_emission_rates,
)
from redworlds.engine.io_tables import recalculate_from_final_demand

EXTENSION = "emissions"
STRESSOR = ("emission_type1", "air")
OTHER_STRESSOR = ("emission_type2", "water")


def _account(mrio: pymrio.IOSystem) -> Any:
    """The test world's emissions account; pymrio types its tables as optional."""
    return getattr(mrio, EXTENSION)


def _scale(mrio: pymrio.IOSystem, products: dict, households: dict | None = None) -> pymrio.IOSystem:
    return scale_emission_rates(mrio, products, households, extension=EXTENSION, stressor=STRESSOR)


def test_only_the_named_cells_rate_moves_and_output_is_unchanged(test_mrio: pymrio.IOSystem) -> None:
    """Halving one product's rate halves its emissions after a re-solve; output and other cells stay."""
    result = recalculate_from_final_demand(_scale(test_mrio, {("reg1", "mining"): 0.5}))

    before, after = _account(test_mrio).F, _account(result).F
    assert after.loc[STRESSOR, ("reg1", "mining")] == pytest.approx(0.5 * before.loc[STRESSOR, ("reg1", "mining")])
    assert after.loc[STRESSOR, ("reg2", "mining")] == pytest.approx(before.loc[STRESSOR, ("reg2", "mining")])
    assert after.loc[OTHER_STRESSOR].to_numpy() == pytest.approx(before.loc[OTHER_STRESSOR].to_numpy())
    assert result.x is not None and test_mrio.x is not None
    assert result.x.to_numpy() == pytest.approx(test_mrio.x.to_numpy())


def test_households_own_emissions_move_by_their_regions_factor(test_mrio: pymrio.IOSystem) -> None:
    """A household factor scales that region's direct emissions, across categories, and survives a re-solve."""
    result = recalculate_from_final_demand(_scale(test_mrio, {}, {"reg2": 0.8}))

    before, after = _account(test_mrio).F_Y.astype(float), _account(result).F_Y
    assert after.loc[STRESSOR, "reg2"].to_numpy() == pytest.approx(0.8 * before.loc[STRESSOR, "reg2"].to_numpy())
    assert after.loc[STRESSOR, "reg1"].to_numpy() == pytest.approx(before.loc[STRESSOR, "reg1"].to_numpy())


def test_rates_and_flows_agree_before_a_re_solve(test_mrio: pymrio.IOSystem) -> None:
    """S and F are scaled together, so the unsolved copy is consistent with itself."""
    result = _scale(test_mrio, {("reg3", "food"): 0.7}, {"reg3": 0.7})

    account = _account(result)
    rebuilt = pymrio.calc_F(account.S, test_mrio.x)
    assert account.F.loc[STRESSOR].to_numpy() == pytest.approx(rebuilt.loc[STRESSOR].to_numpy())


def test_the_input_system_is_not_mutated(test_mrio: pymrio.IOSystem) -> None:
    """The step works on a copy."""
    before = _account(test_mrio).S.copy()

    _scale(test_mrio, {("reg1", "food"): 0.1}, {"reg1": 0.1})

    assert _account(test_mrio).S.equals(before)


def test_unknown_cells_and_negative_factors_are_refused(test_mrio: pymrio.IOSystem) -> None:
    """A region or product not in the table, or a negative factor, is an error."""
    with pytest.raises(ValueError, match="not in the table"):
        _scale(test_mrio, {("nowhere", "food"): 0.5})
    with pytest.raises(ValueError, match="not in the table"):
        _scale(test_mrio, {}, {"nowhere": 0.5})
    with pytest.raises(ValueError, match="non-negative"):
        _scale(test_mrio, {("reg1", "food"): -0.1})


RATES = pd.DataFrame(
    [
        ("reg1", 2011, "making", -0.02),
        ("reg1", 2025, "making", -0.01),
        ("reg1", 2011, "moving", 0.01),
        ("reg2", 2011, "making", 0.0),
    ],
    columns=["region", "year", "variable", "value"],
)
GROUPS = {"food": "making", "manufactoring": "making", "transport": "moving"}


def test_cumulative_factor_compounds_each_period_over_the_years_that_have_passed() -> None:
    """A period runs to the next row's year; the last runs on."""
    cell = RATES[(RATES["region"] == "reg1") & (RATES["variable"] == "making")]

    assert cumulative_factor(cell, 2011) == pytest.approx(1.0)
    assert cumulative_factor(cell, 2020) == pytest.approx(0.98**9)
    assert cumulative_factor(cell, 2030) == pytest.approx(0.98**14 * 0.99**5)


def test_group_factors_refuse_a_year_before_the_first_period() -> None:
    """There is no factor before the rates start."""
    with pytest.raises(ValueError, match="start"):
        group_factors(RATES, 2000)


def test_intensity_factors_reach_every_product_of_a_group_and_households() -> None:
    """Each product takes its group's factor; households take the household group's; other products none."""
    products, households = intensity_factors(RATES, 2021, GROUPS, household_group="moving")

    assert products[("reg1", "food")] == pytest.approx(0.98**10)
    assert products[("reg1", "manufactoring")] == pytest.approx(0.98**10)
    assert products[("reg1", "transport")] == pytest.approx(1.01**10)
    assert products[("reg2", "food")] == pytest.approx(1.0)
    assert ("reg1", "mining") not in products
    assert households == {"reg1": pytest.approx(1.01**10)}


def test_apply_intensity_scales_emissions_and_re_solves(test_mrio: pymrio.IOSystem) -> None:
    """The applied world is calculated, its output unchanged, its group's emissions moved by the factor."""
    result = apply_intensity(test_mrio, RATES, 2021, GROUPS, "moving", extension=EXTENSION, stressor=STRESSOR)

    before, after = _account(test_mrio), _account(result)
    assert after.F.loc[STRESSOR, ("reg1", "food")] == pytest.approx(0.98**10 * before.F.loc[STRESSOR, ("reg1", "food")])
    assert after.F.loc[STRESSOR, ("reg1", "mining")] == pytest.approx(before.F.loc[STRESSOR, ("reg1", "mining")])
    assert after.F_Y.loc[STRESSOR, "reg1"].to_numpy() == pytest.approx(
        1.01**10 * before.F_Y.loc[STRESSOR, "reg1"].astype(float).to_numpy()
    )
    assert after.D_cba is not None


def test_a_share_another_step_sets_is_left_alone(test_mrio: pymrio.IOSystem) -> None:
    """Three tenths of the product's CO2 is out of reach of its rate; the rest falls as before."""
    cell = ("reg1", "food")
    shares = {cell: 0.3}
    result = apply_intensity(
        test_mrio, RATES, 2021, GROUPS, "moving", extension=EXTENSION, stressor=STRESSOR, untouched_shares=shares
    )
    expected = (0.3 + 0.7 * 0.98**10) * _account(test_mrio).F.loc[STRESSOR, cell]
    assert _account(result).F.loc[STRESSOR, cell] == pytest.approx(expected)
