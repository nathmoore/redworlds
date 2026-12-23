"""Tests for the emission-rate step (src/redworlds/engine/emission_rates.py), on pymrio's test world."""

from typing import Any

import pandas as pd
import pymrio
import pytest

from redworlds.engine.emission_rates import (
    add_part,
    apply_intensity,
    cumulative_factor,
    group_factors,
    intensity_factors,
    rebuild_co2_equivalent,
    scale_emission_rates,
    scale_part,
)
from redworlds.engine.io_tables import GHG_EXTENSION, recalculate_from_final_demand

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


PART = ("vans", "part of it")


def _with_part(mrio: pymrio.IOSystem) -> pymrio.IOSystem:
    """A copy of the test world with an account that holds a quarter of the stressor in every cell."""
    world = mrio.copy()
    account = _account(world)
    unit = pd.DataFrame({"unit": ["kg"]}, index=pd.Index([PART[1]]))
    part = pymrio.Extension(name=PART[0], unit=unit)
    for name in ("F", "F_Y", "S", "S_Y"):
        table = getattr(account, name).loc[[STRESSOR]].astype(float) * 0.25
        table.index = pd.Index([PART[1]])
        setattr(part, name, table)
    setattr(world, PART[0], part)
    return world


def test_a_part_taken_out_and_put_back_leaves_the_total_as_it_was(test_mrio: pymrio.IOSystem) -> None:
    world = _with_part(test_mrio)

    without = add_part(world, PART, -1.0, EXTENSION, STRESSOR)
    again = add_part(without, PART, 1.0, EXTENSION, STRESSOR)

    before = _account(world).F.loc[STRESSOR].astype(float)
    assert _account(without).F.loc[STRESSOR].to_numpy() == pytest.approx(0.75 * before.to_numpy())
    assert _account(again).F.loc[STRESSOR].to_numpy() == pytest.approx(before.to_numpy())


def test_scaling_a_part_moves_it_and_the_total_by_the_same_amount(test_mrio: pymrio.IOSystem) -> None:
    """Halving a quarter of a region's emissions takes an eighth off them, in industries and households alike."""
    world = _with_part(test_mrio)

    result = recalculate_from_final_demand(scale_part(world, PART, {"reg1": 0.5}, EXTENSION, STRESSOR))

    for name in ("F", "F_Y"):
        before, after = getattr(_account(world), name).loc[STRESSOR], getattr(_account(result), name).loc[STRESSOR]
        assert after["reg1"].to_numpy() == pytest.approx(0.875 * before["reg1"].to_numpy(dtype=float))
        assert after["reg2"].to_numpy() == pytest.approx(before["reg2"].to_numpy(dtype=float))
        part = getattr(getattr(result, PART[0]), name).loc[PART[1]]
        assert part["reg1"].to_numpy() == pytest.approx(0.125 * before["reg1"].to_numpy(dtype=float))


def test_apply_intensity_leaves_an_untouched_part_alone(test_mrio: pymrio.IOSystem) -> None:
    """The rates reach only what is left when the part is taken out."""
    world = _with_part(test_mrio)

    plain = apply_intensity(world, RATES, 2021, GROUPS, "moving", extension=EXTENSION, stressor=STRESSOR)
    spared = apply_intensity(
        world, RATES, 2021, GROUPS, "moving", extension=EXTENSION, stressor=STRESSOR, untouched_part=PART
    )

    before = _account(world).F.loc[STRESSOR].to_numpy(dtype=float)
    expected = 0.25 * before + 0.75 * _account(plain).F.loc[STRESSOR].to_numpy(dtype=float)
    assert _account(spared).F.loc[STRESSOR].to_numpy() == pytest.approx(expected)


def _impacts(mrio: pymrio.IOSystem) -> Any:
    """The two-gas account of :func:`_two_gas_world`."""
    return getattr(mrio, GHG_EXTENSION)


def _two_gas_world(mrio: pymrio.IOSystem) -> pymrio.IOSystem:
    """The test world with a CO2 row in Gg and a CO2-equivalent row in kg: the CO2 plus 30% of other gases."""
    result = mrio.copy()
    account = pymrio.Extension(
        name="impacts", unit=pd.DataFrame({"unit": ["Gg", "kg CO2 eq."]}, index=pd.Index(["co2", "co2e"]))
    )
    for name in ("F", "F_Y", "S", "S_Y"):
        co2 = getattr(_account(mrio), name).loc[STRESSOR].astype(float)
        setattr(account, name, pd.DataFrame({"co2": co2, "co2e": co2 * 1e6 * 1.3}).T)
    setattr(result, GHG_EXTENSION, account)
    return recalculate_from_final_demand(result)


def test_co2_equivalent_is_the_walked_co2_plus_the_other_gases_at_their_old_rate(test_mrio: pymrio.IOSystem) -> None:
    """Halve every CO2 rate: CO2-equivalent becomes half the CO2 plus all of the other gases, in kg."""
    base = _two_gas_world(test_mrio)
    cells = {(region, product): 0.5 for region in base.get_regions() for product in base.get_sectors()}
    homes = dict.fromkeys(base.get_regions(), 0.5)
    walked = recalculate_from_final_demand(scale_emission_rates(base, cells, homes, "impacts", "co2"))

    result = rebuild_co2_equivalent(walked, base, co2e_stressor="co2e", co2_stressor="co2")

    then, now = _impacts(base), _impacts(result)
    for name in ("F", "F_Y", "D_cba_reg"):
        expected = getattr(then, name).loc["co2"] * 1e6 * (0.5 + 0.3)
        assert getattr(now, name).loc["co2e"].to_numpy(dtype=float) == pytest.approx(expected.to_numpy(dtype=float))
        walked_co2 = getattr(_impacts(walked), name).loc["co2"].to_numpy(dtype=float)
        assert getattr(now, name).loc["co2"].to_numpy(dtype=float) == pytest.approx(walked_co2)


def test_an_unwalked_world_keeps_its_co2_equivalent(test_mrio: pymrio.IOSystem) -> None:
    base = _two_gas_world(test_mrio)
    result = rebuild_co2_equivalent(base, base, co2e_stressor="co2e", co2_stressor="co2")

    before, after = _impacts(base).F.loc["co2e"], _impacts(result).F.loc["co2e"]
    assert after.to_numpy() == pytest.approx(before.to_numpy())


def test_fuel_nobody_burns_leaks_nothing(test_mrio: pymrio.IOSystem) -> None:
    """A fuel product half of whose output is needed gives off half its other gases; its CO2 is left to the walk."""
    base = _two_gas_world(test_mrio)
    cell = ("reg1", "mining")
    result = rebuild_co2_equivalent(base, base, {cell: 0.5}, co2e_stressor="co2e", co2_stressor="co2")

    co2 = _impacts(base).F.loc["co2", cell] * 1e6
    assert _impacts(result).F.loc["co2e", cell] == pytest.approx(co2 * (1.0 + 0.15))


def test_a_product_with_no_co2_equivalent_left_is_not_given_a_negative_one(test_mrio: pymrio.IOSystem) -> None:
    """The walk sets a wind farm's rates to zero, both rows; taking the old CO2 off zero must not go below it."""
    base = _two_gas_world(test_mrio)
    cell = {("reg1", "mining"): 0.0}
    walked = scale_emission_rates(scale_emission_rates(base, cell, {}, "impacts", "co2"), cell, {}, "impacts", "co2e")
    walked = recalculate_from_final_demand(walked)

    result = rebuild_co2_equivalent(walked, base, co2e_stressor="co2e", co2_stressor="co2")

    assert _impacts(result).S.loc["co2e", ("reg1", "mining")] == 0.0
