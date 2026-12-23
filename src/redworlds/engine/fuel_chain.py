"""How much fuel must still be made when its buyers burn less of it than they buy.

The walk's fuel steps change what a buyer emits for each unit it makes: a haulier with electric trucks, a home
with a heat pump. They do not change what it buys, so the table goes on refining petrol that nobody burns.
This works out how much of each fuel product is still needed if every buyer buys fuel in step with what it burns,
and follows it back up the chain: less petrol needs less crude oil.

Some fuel is bought by no one who burns it: gas wells count as investment, and fuel goes into stock. That part moves
with the fuel that is burnt.

The answer is one factor per fuel product, on its emission rate. Money still flows as before; the fuel that
is not needed is not emitted for.
"""

from collections.abc import Collection

import numpy as np
import pandas as pd
import pymrio


def burnt_per_unit(rates: pd.Series, base_rates: pd.Series) -> pd.Series:
    """Return the fuel each buyer burns per unit against the base year: 1 where it burnt none then."""
    burnt = base_rates > 0.0
    return (rates / base_rates.where(burnt)).where(burnt, 1.0)


def fuel_still_needed(
    mrio: pymrio.IOSystem, burnt: pd.Series, burnt_by_final: pd.Series, fuels: Collection[str]
) -> dict[tuple[str, str], float]:
    """Return {(region, fuel product): the output its burners still need, over the output they buy in the table}.

    Args:
        mrio: A calculated world. Not mutated.
        burnt: Fuel burnt per unit of output against the base year, by (region, product). What the fuel
            products themselves buy is left to the chain.
        burnt_by_final: The same for each column of final demand that burns fuel. A column left out burns none,
            and what it buys moves with the rest.
        fuels: The products that make and deliver fuel.
    """
    assert mrio.A is not None and mrio.x is not None and mrio.Y is not None
    output = mrio.x.iloc[:, 0]
    is_fuel = output.index.get_level_values(1).isin(list(fuels))
    bought = mrio.A.loc[is_fuel, ~is_fuel].to_numpy() * output[~is_fuel].to_numpy()
    burners = mrio.Y.loc[is_fuel, burnt_by_final.index].to_numpy()
    still_bought = bought @ burnt.reindex(output.index)[~is_fuel].to_numpy(dtype=float)
    still_bought += burners @ burnt_by_final.to_numpy(dtype=float)
    bought_now = bought.sum(axis=1) + burners.sum(axis=1)
    within = mrio.A.loc[is_fuel, is_fuel].to_numpy()
    made = np.linalg.solve(np.eye(len(within)) - within, np.column_stack([still_bought, bought_now]))
    needed = pd.DataFrame(made, index=output.index[is_fuel], columns=["still", "now"])
    factors = needed["still"] / needed["now"].where(needed["now"] > 0.0)
    return factors.fillna(1.0).clip(lower=0.0).to_dict()
