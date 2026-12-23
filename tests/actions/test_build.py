"""Tests for the BUILD action (src/redworlds/actions/build.py).

All tests use the ``test_mrio`` fixture from conftest.py — no EXIOBASE needed.

When implemented, these tests should verify:
- CapEx is correctly spread over the build period (budget / build_years per year)
- The energy mix is only updated after the build period completes
- The returned IO system is a new object (original not mutated)
- Economy is rebalanced after the build (total output conserved)
- Invalid region or technology raises a clear error

TODO: implement — see GitHub issue #6
"""

from typing import Any

import numpy as np
import pymrio
import pytest

from redworlds.actions.build import (
    TJ_PER_TWH,
    apply_build,
    apply_build_construction,
    apply_build_operation,
    fossil_purchases_twh,
    fossil_share_displaced,
)
from redworlds.engine.currency import CONVERSION_FACTOR
from redworlds.engine.io_tables import GFCF, HOUSEHOLDS
from redworlds.engine.prices import purchaser_to_basic


def test_build_spreads_capex_linearly(test_mrio: pymrio.IOSystem) -> None:
    """CapEx should be evenly distributed across the build period."""
    split = {"food": 0.4, "mining": 0.6}
    result = apply_build(
        mrio=test_mrio,
        region="reg1",
        technology="offshore_wind",
        budget=1_000_000,
        build_years=5,
        current_year=1,
        capex_split=split,
    )
    assert result is not test_mrio, "apply_build should return a new IO system"
    assert result.Y is not None and test_mrio.Y is not None
    added = float((result.Y - test_mrio.Y).to_numpy().sum())
    assert added == pytest.approx(purchaser_to_basic(1_000_000) / CONVERSION_FACTOR / 5)
    assert result.Y.loc[("reg1", "food"), ("reg1", GFCF)] - test_mrio.Y.loc[
        ("reg1", "food"), ("reg1", GFCF)
    ] == pytest.approx(added * 0.4)


def test_build_after_construction_is_identity(test_mrio: pymrio.IOSystem) -> None:
    result = apply_build(test_mrio, "reg1", "nuclear", 100.0, 5, 6, {"food": 1.0})
    assert result.Y is not None and test_mrio.Y is not None
    assert result.Y.equals(test_mrio.Y)


def test_build_reallocation_is_budget_neutral(test_mrio: pymrio.IOSystem) -> None:
    result = apply_build_construction(test_mrio, "reg1", 1.0, {"food": 1.0}, reallocate=True)
    assert result.Y is not None and test_mrio.Y is not None
    assert float(result.Y.to_numpy().sum()) == pytest.approx(float(test_mrio.Y.to_numpy().sum()))


def test_build_can_be_paid_for_by_households_weighted_by_elasticity(test_mrio: pymrio.IOSystem) -> None:
    """Household-funded reallocation leaves investment alone and takes most from the high-weight product."""
    assert test_mrio.Y is not None

    def build(weights: dict[str, float] | None) -> pymrio.IOSystem:
        return apply_build_construction(
            test_mrio,
            "reg1",
            1_000.0,
            {"food": 1.0},
            reallocate=True,
            reallocate_from=(HOUSEHOLDS,),
            reallocation_weights=weights,
        )

    flat = build(None)
    weighted = build({"transport": 3.0})
    assert flat.Y is not None and weighted.Y is not None

    injected = purchaser_to_basic(1_000.0) / CONVERSION_FACTOR
    gfcf_change = float((weighted.Y[("reg1", GFCF)] - test_mrio.Y[("reg1", GFCF)]).sum())
    assert gfcf_change == pytest.approx(injected)
    assert float(weighted.Y.to_numpy().sum()) == pytest.approx(float(test_mrio.Y.to_numpy().sum()))
    transport = (slice(None), "transport")
    households = ("reg1", HOUSEHOLDS)
    assert weighted.Y.loc[transport, households].sum() < flat.Y.loc[transport, households].sum()


ENERGY: dict[str, Any] = {"energy_extension": "emissions", "energy_stressor": ("emission_type1", "air")}


def _bought_twh(mrio: pymrio.IOSystem, region: str, product: str) -> float:
    """TWh of one product a region buys, from every supplier, at each supplier's own price."""
    return fossil_purchases_twh(mrio, region, (product,), **ENERGY)


@pytest.mark.parametrize("replaced_per_twh", [1.0, 0.5])
def test_build_operation_replaces_energy_and_not_money(test_mrio: pymrio.IOSystem, replaced_per_twh: float) -> None:
    """Every buyer gives up a share of its fossil kWh and takes the built plant's in proportion."""
    assert test_mrio.A is not None and test_mrio.Y is not None and test_mrio.x is not None
    result = apply_build_operation(
        test_mrio, "reg1", "mining", 0.001, replaced_per_twh=replaced_per_twh, fossil_sectors=("food",), **ENERGY
    )
    assert result.A is not None and result.Y is not None

    twh = getattr(test_mrio, ENERGY["energy_extension"]).F.loc[ENERGY["energy_stressor"]] / TJ_PER_TWH
    price = test_mrio.x["indout"] / twh
    food, mine = (slice(None), "food"), ("reg1", "mining")
    given_up = taken = 0.0
    for before, after, scale in (
        (test_mrio.A, result.A, test_mrio.x.loc[("reg1", slice(None)), "indout"]),
        (test_mrio.Y, result.Y, 1.0),
    ):
        change = (after - before).loc[:, ("reg1", slice(None))] * scale
        given_up -= change.loc[food, :].div(price.loc[food], axis="index").to_numpy().sum()
        taken += change.loc[mine].sum() / price.loc[mine]
    assert taken == pytest.approx(0.001)
    assert given_up == pytest.approx(0.001 * replaced_per_twh)
    others = [label for label in test_mrio.A.index if label[1] != "food" and label != mine]
    assert np.allclose(result.A.loc[others], test_mrio.A.loc[others])


def test_build_operation_needs_a_positive_replacement(test_mrio: pymrio.IOSystem) -> None:
    with pytest.raises(ValueError, match="replaced_per_twh"):
        apply_build_operation(
            test_mrio, "reg1", "mining", 0.001, replaced_per_twh=0.0, fossil_sectors=("food",), **ENERGY
        )


def test_fossil_purchases_leave_out_what_the_table_gives_no_energy_for(test_mrio: pymrio.IOSystem) -> None:
    """A supplier with output and no kWh has no price, so its sales cannot be read as energy."""
    whole = _bought_twh(test_mrio, "reg1", "food")
    changed = test_mrio.copy()
    getattr(changed, ENERGY["energy_extension"]).F.loc[ENERGY["energy_stressor"], ("reg2", "food")] = 0.0
    assert 0.0 < _bought_twh(changed, "reg1", "food") < whole


def test_build_operation_rejects_more_than_the_fossil_pool(test_mrio: pymrio.IOSystem) -> None:
    with pytest.raises(ValueError, match="exceeds"):
        apply_build_operation(
            test_mrio,
            "reg1",
            "mining",
            generation_twh=1e12,
            fossil_sectors=("food",),
            energy_extension="emissions",
            energy_stressor=("emission_type1", "air"),
        )


def test_fossil_share_displaced_grows_with_the_build_and_is_unbounded_where_nothing_is_left(
    test_mrio: pymrio.IOSystem,
) -> None:
    """The share says how much of the region's fossil purchases one build replaces; above 1 it does not fit."""

    def share(twh: float, fossil: tuple[str, ...]) -> float:
        return fossil_share_displaced(test_mrio, "reg1", twh, fossil_sectors=fossil, **ENERGY)

    assert 0.0 < share(0.001, ("food",)) < 1.0
    assert share(0.002, ("food",)) == pytest.approx(2.0 * share(0.001, ("food",)))
    assert share(0.001, ()) == float("inf")
