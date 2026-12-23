"""The electric share of a fleet of vehicles, from the electric share of what is sold.

A fleet turns over slowly. Each year one vehicle in ``life`` is scrapped, and sales replace it
and add whatever the fleet grows by. So the electric share of the fleet trails the electric
share of sales by about a vehicle's life::

    sold      = fleet - fleet last year * (1 - 1 / life)
    electric  = electric last year * (1 - 1 / life) + sold * electric share of sales

The fleet's size matters only as a ratio, so any measure that grows with it will do (the walk
uses how much driving is needed). Scrapping takes the same share of electric and fuel vehicles,
which overstates early electric scrapping a little, because electric vehicles are young.

References:
  - docs/plans/03-research.md — R12 (the turnover rule and vehicle lives)
"""

import pandas as pd


def electric_share_of_fleet(fleet: pd.Series, sales_share: pd.Series, life: float, start_share: float) -> pd.Series:
    """Return the electric share of the fleet by year.

    Args:
        fleet: The fleet's size by year, in any unit, with no year missing.
        sales_share: The electric share of sales in each of those years.
        life: How many years a vehicle lasts.
        start_share: The electric share of the fleet in the first year.

    Raises:
        ValueError: If the life is under a year, a share is outside 0 to 1, or the fleet is not positive.
    """
    if life < 1.0:
        raise ValueError(f"a vehicle must last a year or more; got {life}")
    if not 0.0 <= start_share <= 1.0 or not sales_share.between(0.0, 1.0).all():
        raise ValueError("electric shares must lie between 0 and 1")
    if (fleet <= 0.0).any():
        raise ValueError("the fleet must be positive in every year")
    kept = 1.0 - 1.0 / life
    electric = float(fleet.iloc[0]) * start_share
    shares = [start_share]
    for last_year, year in zip(fleet.index[:-1], fleet.index[1:], strict=True):
        sold = max(float(fleet[year]) - float(fleet[last_year]) * kept, 0.0)
        electric = electric * kept + sold * float(sales_share[year])
        electric = min(electric, float(fleet[year]))
        shares.append(electric / float(fleet[year]))
    return pd.Series(shares, index=fleet.index)
