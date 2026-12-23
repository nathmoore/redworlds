"""Steel and cement by tonnes: how much a region makes in a year, and a table that makes it.

Two halves that know nothing of each other.

**The rule: tonnes a year.** What levels off as a region gets richer is the *stock* of
buildings, roads and machines, not the yearly flow (Pauliuk, Wang and Müller 2013 for steel;
Cao et al. 2020 for cement). So the rule has three parts, each a function of its own:

1. *How much stock is wanted.* Tonnes per head, rising with income to a ceiling
   (:func:`wanted_stock`).
2. *How fast it is built.* The share of the gap between wanted and standing stock closed
   each year: the build speed. :func:`flat_build_speed` gives one number for every year. It
   is a separate function so that it can be replaced by one that reads more of the region
   (urban growth, the age of its population, investment) with nothing else changed.
3. *What is made.* Replacement of what wears out, plus new building
   (:func:`production_path`).

A fast builder gives a high early peak and then a fall to replacement; a slow one gives a
low plateau with no peak. One dial covers both.

**The table: output set to those tonnes.** :func:`set_product_output` scales what every buyer
buys of a product from a region, all by one factor, so that its output is a given amount.

References:
  - docs/design/technology_change.md — "Testing it: cement per person against income"
  - docs/design/how_we_predict_the_future.md — "Steel and cement"
"""

from collections.abc import Mapping
from dataclasses import dataclass

import numpy as np
import pandas as pd
import pymrio


@dataclass(frozen=True)
class StockCurve:
    """How the stock a region wants rises with its income, and how long the stock lasts.

    Attributes:
        ceiling: Tonnes per head wanted at very high income.
        half_income: Income per head at which half the ceiling is wanted.
        steepness: How sharply the curve climbs around ``half_income``.
        lifetime: Years over which stock wears out: ``1 / lifetime`` of it is replaced a year.
    """

    ceiling: float
    half_income: float
    steepness: float
    lifetime: float


def wanted_stock(income: float, curve: StockCurve) -> float:
    """Return the tonnes per head a region of this income per head wants standing."""
    return curve.ceiling / (1.0 + (curve.half_income / income) ** curve.steepness)


def flat_build_speed(speed: float, drivers: pd.DataFrame) -> pd.Series:
    """Return the same build speed for every year of ``drivers``.

    The simplest build-speed rule. A fuller one takes the same ``drivers`` (a row per year,
    with ``income``, ``population`` and any column added later) and returns the same shape.
    """
    return pd.Series(speed, index=drivers.index, dtype=float)


def stock_after(production: pd.Series, lifetime: float, stock: float = 0.0) -> float:
    """Return the stock standing after a run of yearly production, wearing out at ``1 / lifetime`` a year."""
    for made in production:
        stock = stock * (1.0 - 1.0 / lifetime) + made
    return stock


def rule_production(stock: float, wanted: float, speed: float, lifetime: float) -> float:
    """Return one year's production: replacement, plus ``speed`` of the gap to the wanted stock. Never below zero."""
    return max(stock / lifetime + speed * (wanted - stock), 0.0)


def production_path(
    drivers: pd.DataFrame,
    curve: StockCurve,
    speeds: pd.Series,
    stock: float,
    gap_per_head: float = 0.0,
    gap_fade: float = 1.0,
) -> pd.Series:
    """Return tonnes made in each year of ``drivers``, from the stock standing before the first.

    Args:
        drivers: One row per consecutive year: ``income`` (per head) and ``population``.
        curve: The stock wanted against income, and its lifetime.
        speeds: The build speed in each year.
        stock: Tonnes standing at the start of the first year.
        gap_per_head: Tonnes per head by which the last recorded year stood above the rule.
            A region that makes more than it builds with (an exporter, a boom) does not drop
            to the rule at once.
        gap_fade: The share of that gap that closes each year.
    """
    made: list[float] = []
    rows = zip(drivers["income"], drivers["population"], speeds.loc[drivers.index], strict=True)
    for step, (income, population, speed) in enumerate(rows, start=1):
        wanted = wanted_stock(income, curve) * population
        carried = gap_per_head * (1.0 - gap_fade) ** step * population
        year_made = max(rule_production(stock, wanted, speed, curve.lifetime) + carried, 0.0)
        made.append(year_made)
        stock = stock * (1.0 - 1.0 / curve.lifetime) + year_made
    return pd.Series(made, index=drivers.index, dtype=float)


def set_product_output(
    mrio: pymrio.IOSystem, targets: Mapping[tuple[str, str], float]
) -> tuple[pymrio.IOSystem, dict[tuple[str, str], float]]:
    """Scale what buyers buy of each named product so that its output is the given amount.

    Every purchase of the product from the region, by any industry (``A``) or final consumer
    (``Y``) anywhere, is multiplied by one factor, as ``engine.electricity.scale_electricity_use``
    does for electricity. Buyers' own output is not held: less steel bought means less ore
    and coke dug, and that is counted. The money a buyer no longer spends is not re-spent.

    The factors are found exactly, with no search. Scaling the target rows is the same as
    adding some extra output ``u`` on them, which raises total output by the target columns of
    ``L`` times ``u``; asking for the targets gives one small linear system in ``u``.

    Args:
        mrio: A calculated system (``A``, ``Y``, ``L`` and ``x``). Not mutated.
        targets: {(region, product): output wanted, in the table's money}.

    Returns:
        An uncalculated copy with new ``A`` and ``Y`` (call
        ``recalculate_from_technical_coefficients``), and {(region, product): factor}.

    Raises:
        ValueError: If a target cannot be met by scaling purchases (its factor would not be positive).
    """
    if mrio.A is None or mrio.Y is None or mrio.L is None or mrio.x is None:
        raise ValueError("set_product_output needs a calculated system")
    cells = list(targets)
    wanted = np.array([targets[cell] for cell in cells], dtype=float)
    output = mrio.x.iloc[:, 0].loc[cells].to_numpy(dtype=float)
    extra = np.linalg.solve(mrio.L.loc[cells, cells].to_numpy(dtype=float), wanted - output)
    # Output on a target row is what buyers would have bought unscaled, plus the extra.
    unscaled = wanted - extra
    if (unscaled <= 0.0).any() or (wanted < 0.0).any():
        raise ValueError(f"no positive factor gives the outputs asked for in {cells}")
    factors = wanted / unscaled
    result = mrio.copy()
    assert result.A is not None and result.Y is not None
    result.A = result.A.astype(float)
    result.Y = result.Y.astype(float)
    result.A.loc[cells, :] = result.A.loc[cells, :].mul(factors, axis=0)
    result.Y.loc[cells, :] = result.Y.loc[cells, :].mul(factors, axis=0)
    return result, dict(zip(cells, (float(factor) for factor in factors), strict=True))
