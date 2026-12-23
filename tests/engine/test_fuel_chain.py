"""Tests for the fuel still needed when buyers burn less than they buy (src/redworlds/engine/fuel_chain.py)."""

import pandas as pd
import pymrio
import pytest

from redworlds.engine.fuel_chain import burnt_per_unit, fuel_still_needed

PRODUCTS = ("crude", "petrol", "haulage")
CELLS = pd.MultiIndex.from_product([["North"], PRODUCTS])
FINAL = pd.MultiIndex.from_tuples([("North", "Households"), ("North", "Investment")])


@pytest.fixture
def chain() -> pymrio.IOSystem:
    """Crude goes into petrol alone, half its value. Petrol: 50 to haulage, 50 to homes; haulage: 200, all to homes."""
    a = pd.DataFrame([[0.0, 0.5, 0.0], [0.0, 0.0, 0.25], [0.0, 0.0, 0.0]], index=CELLS, columns=CELLS)
    y = pd.DataFrame([[0.0, 0.0], [50.0, 0.0], [200.0, 0.0]], index=CELLS, columns=FINAL)
    return pymrio.IOSystem(A=a, Y=y, x=pd.DataFrame({"indout": [50.0, 100.0, 200.0]}, index=CELLS))


def _burnt(haulage: float, homes: float) -> tuple[pd.Series, pd.Series]:
    return pd.Series([1.0, 1.0, haulage], index=CELLS), pd.Series([homes, 1.0], index=FINAL)


def test_nothing_changes_while_everyone_burns_what_they_buy(chain: pymrio.IOSystem) -> None:
    needed = fuel_still_needed(chain, *_burnt(1.0, 1.0), fuels=("crude", "petrol"))

    assert needed == pytest.approx({("North", "crude"): 1.0, ("North", "petrol"): 1.0})


def test_less_petrol_burnt_needs_less_petrol_and_less_crude(chain: pymrio.IOSystem) -> None:
    """Homes stop burning petrol and haulage burns 40% less: 30 of the 100 is still needed, and as much of the crude."""
    needed = fuel_still_needed(chain, *_burnt(0.6, 0.0), fuels=("crude", "petrol"))

    assert needed == pytest.approx({("North", "crude"): 0.3, ("North", "petrol"): 0.3})


def test_fuel_put_into_stock_moves_with_the_fuel_that_is_burnt(chain: pymrio.IOSystem) -> None:
    """Investment also buys 100 of petrol and burns none. Those who burn it need 30 of their 100, so 30% is made."""
    assert chain.Y is not None and chain.x is not None
    chain.Y.loc[("North", "petrol"), ("North", "Investment")] = 100.0
    chain.x["indout"] = [100.0, 200.0, 200.0]
    burnt, by_final = _burnt(0.6, 0.0)

    needed = fuel_still_needed(chain, burnt, by_final.drop(("North", "Investment")), fuels=("crude", "petrol"))

    assert needed == pytest.approx({("North", "crude"): 0.3, ("North", "petrol"): 0.3})


def test_a_buyer_that_burnt_nothing_goes_on_buying_as_before() -> None:
    rates = burnt_per_unit(pd.Series([0.5, 3.0]), pd.Series([2.0, 0.0]))

    assert rates.tolist() == [0.25, 1.0]
