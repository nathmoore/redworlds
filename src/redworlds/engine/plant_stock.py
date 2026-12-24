"""Power plants wear out: how much of today's fossil capacity still stands in a later year.

A yearly record of capacity says how much stands, not how old it is. The age is worked out:
plants are built in the year the record rises, and each lasts a stated life. Plants already
standing in the record's first year are of unknown age, so they are spread evenly over the ages
a plant can have, and retire evenly.

**What fills a gap in generation.** Standing plants run as hard as they do in the last year of
the record. Where fossil generation needed is less than they would make, all of them run less, in
proportion. Where it is more, new plants make the rest.

References:
  - docs/plans/03-baseline-walk.md — task 10
"""

from collections.abc import Mapping

import pandas as pd


def standing_capacity(capacity: pd.Series, life: int, last_year: int) -> pd.Series:
    """Return the capacity of the record's plants still standing in each year to ``last_year``.

    Args:
        capacity: Capacity standing by year, a run of years with none missing.
        life: Years a plant lasts.
        last_year: The last year to give.

    Returns:
        Capacity by year from the record's last year on. The first value is the record's.
    """
    first, last = int(capacity.index[0]), int(capacity.index[-1])
    if life <= 0 or list(capacity.index) != list(range(first, last + 1)):
        raise ValueError("standing_capacity needs a positive life and a record with no year missing")
    # {year built: capacity}. The first year's plants were built evenly over one life before it.
    built = {first - age: float(capacity.iloc[0]) / life for age in range(life)}
    for year in range(first + 1, last + 1):
        built = {start: amount for start, amount in built.items() if year - start < life}
        change = float(capacity[year]) - sum(built.values())
        if change >= 0.0:
            built[year] = change
        else:
            built = _close_oldest(built, -change)
    return pd.Series(
        {
            year: sum(amount for start, amount in built.items() if year - start < life)
            for year in range(last, last_year + 1)
        }
    )


def _close_oldest(built: Mapping[int, float], amount: float) -> dict[int, float]:
    """Return the stock with ``amount`` closed before its time, the oldest plants first."""
    left = amount
    result = {}
    for start in sorted(built):
        closed = min(built[start], left)
        left -= closed
        if built[start] > closed:
            result[start] = built[start] - closed
    return result


def plants_kept(firm_needed: float, other_firm: float, fleet: float) -> float:
    """Return the fossil plant a region keeps: what it runs anyway, or more where firm plant would fall short.

    Args:
        firm_needed: Firm plant needed in all, so that the hardest hours are covered.
        other_firm: Firm plant that is not fossil.
        fleet: Fossil plant the region has for the electricity it makes with it.
    """
    return max(fleet, firm_needed - other_firm)


def fossil_by_fuel(
    needed: float, standing: Mapping[str, float], new_plant_shares: Mapping[str, float]
) -> dict[str, float]:
    """Return generation by fuel, filling what is needed from standing plants and then new ones.

    Args:
        needed: Fossil generation needed.
        standing: {fuel: what its standing plants would make at today's hours}.
        new_plant_shares: {fuel: its share of what new plants make}, summing to one.
    """
    if needed < 0.0 or abs(sum(new_plant_shares.values()) - 1.0) > 1e-6:
        raise ValueError("fossil_by_fuel needs a need of zero or more and new-plant shares that sum to one")
    available = sum(standing.values())
    run = min(1.0, needed / available) if available > 0.0 else 0.0
    new = max(needed - available, 0.0)
    return {
        fuel: standing.get(fuel, 0.0) * run + new * new_plant_shares.get(fuel, 0.0)
        for fuel in {**standing, **new_plant_shares}
    }
